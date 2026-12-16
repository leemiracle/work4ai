# Page: Home

# Home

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
- [operator_inference/engine.py](operator_inference/engine.py)
- [pin_tools.py](pin_tools.py)
- [se_engine.py](se_engine.py)
- [trace_filter.py](trace_filter.py)
- [utils.py](utils.py)

</details>



BTD (Binary Transpiler for DNNs) is a deep neural network decompiler that reconstructs full model specifications from compiled DNN executables. It works with models compiled by frameworks like TVM, Glow, and NNFusion, extracting operator types, network topology, dimensions, and parameters. BTD is the first system capable of fully decompiling optimized DNN executables at the binary level.

For detailed information about specific components, see [System Architecture](#2), [Core Decompilation Pipeline](#2.1), [Operator Inference System](#2.2), or [Usage Guide](#3).

## System Overview

BTD takes a compiled x86 DNN executable and produces a functionally equivalent PyTorch model through a multi-stage decompilation process:

```mermaid
flowchart LR
    subgraph "BTD Decompilation System"
        direction TB
        
        input["DNN Executable"] --> inst[Dynamic Instrumentation]
        inst --> trace[Trace Filtering]
        trace --> se[Symbolic Execution]
        se --> shape[Shape Recovery]
        shape --> params[Parameter Extraction]
        
        op_inf[Operator Inference] --> |Operator Types| trace
        
        params --> |topo_list.json| rebuild[Model Rebuilding]
        params --> |meta_data.json| rebuild
        params --> |parameter files| rebuild
        
        rebuild --> output[Rebuilt PyTorch Model]
    end
```

Sources: [README.md:5-14](), [utils.py:10-20]()

## Key Components

The BTD system consists of several interacting components:

```mermaid
flowchart TB
    subgraph "Core Components"
        direction LR
        utils["utils.py<br>Core orchestration"]
        pin["pin_tools.py<br>Intel PIN interfaces"]
        trace["trace_filter.py<br>Trace filtering"]
        se["se_engine.py<br>Symbolic execution"]
        explain["explain.py<br>Shape recovery"]
        mem["mem_slices.py<br>Memory analysis"]
        op_inf["operator_inference<br>Operator type prediction"]
        
        utils ---|"instrumentation calls"| pin
        utils ---|"filtering<br>requests"| trace
        utils ---|"symbolic<br>execution"| se
        utils ---|"shape<br>recovery"| explain
        explain ---|"memory region<br>analysis"| mem
        se ---|"symbolic<br>expressions"| explain
        op_inf ---|"operator<br>types"| utils
    end
```

Sources: [utils.py:14-21](), [README.md:213-234]()

### Dynamic Instrumentation

BTD uses Intel PIN tools for dynamic binary instrumentation, which allows it to:

1. Log function call traces for identifying operator functions
2. Collect memory read/write operations for parameter extraction
3. Generate instruction traces for symbolic execution

The `pin_tools.py` module provides interfaces to various PIN tools:

```mermaid
flowchart LR
    subgraph "PIN Tools"
        func_call["FunCallTrace<br>Function call tracing"]
        inst_trace["InstTrace<br>Instruction tracing"]
        mem_read["MemoryRead<br>Memory read operations"]
        mem_write["MemoryWrite<br>Memory write operations"]
        mem_dump["MemoryDump<br>Parameter extraction"]
    end
    
    pin_tools["pin_tools.py"] --> func_call
    pin_tools --> inst_trace
    pin_tools --> mem_read
    pin_tools --> mem_write
    pin_tools --> mem_dump
```

Sources: [pin_tools.py:119-122](), [pin_tools.py:94-98]()

### Trace Filtering

The trace filtering component performs reverse taint analysis to identify the critical code patterns and data flows in the traced execution. This process:

1. Logs the entire instruction trace during execution
2. Reverses the trace to analyze data dependencies
3. Identifies relevant memory regions and instructions

The `trace_filter.py` module implements a specialized taint tracking algorithm that works backward from outputs to inputs.

Sources: [trace_filter.py:146-156](), [trace_filter.py:262-327]()

### Symbolic Execution

The symbolic execution engine analyzes instruction patterns to understand how computations are performed:

1. Takes filtered instruction traces as input
2. Tracks symbolic expressions for registers and memory
3. Generates expressions that describe how computations are performed

The `se_engine.py` module contains a lightweight symbolic execution engine that focuses on operations relevant to neural networks.

Sources: [se_engine.py:169-397](), [se_engine.py:86-118]()

### Shape Recovery

Shape recovery extracts tensor dimensions by analyzing:

1. Memory access patterns during execution
2. Symbolic expressions from the execution trace
3. Function parameters identified during tracing

The `explain.py` module implements specialized heuristics for inferring shapes from observed behaviors, with different strategies for various operator types (convolution, dense, pooling, etc.)

Sources: [explain.py:302-502](), [utils.py:562-680]()

### Parameter Extraction

This component extracts model weights and biases by:

1. Identifying memory regions containing parameters
2. Parsing memory dumps to extract numerical values
3. Reconstructing parameter tensors with the correct shapes

Parameters are stored in JSON files for later use during model rebuilding.

Sources: [utils.py:562-680](), [pin_tools.py:309-380]()

### Operator Inference

BTD uses a machine learning approach to identify operator types from assembly code:

```mermaid
flowchart TB
    subgraph "Operator Inference System"
        direction TB
        
        asm["Assembly Functions"] --> tokenize[Tokenization]
        tokenize --> embeddings[BPE Embeddings]
        embeddings --> attn[Attention Model]
        attn --> predict[Operator Prediction]
    end
```

The system is located in the `operator_inference` directory and uses attention-based neural networks to classify assembly functions into operator types.

Sources: [operator_inference/engine.py:1-175](), [README.md:216-219]()

### Network Topology Reconstruction

The system reconstructs the network topology by:

1. Analyzing function call traces to identify the execution order
2. Tracking memory dependencies between operators
3. Building a directed graph representing data flow

The result is stored in `topo_list.json` which defines the connectivity between operators.

Sources: [utils.py:344-371](), [README.md:112-136]()

## Workflow

The typical workflow for decompiling a DNN executable consists of these steps:

```mermaid
flowchart TB
    subgraph "Decompilation Workflow"
        direction TB
        
        exec["DNN Executable"] --> trace[Trace Collection]
        trace --> filter[Trace Filtering]
        filter --> symex[Symbolic Execution]
        
        disasm["Disassembled Functions"] --> op_inf[Operator Inference]
        op_inf --> |Operator types| topo[Network Topology]
        
        symex --> shape[Shape Recovery]
        shape --> |Dimensions| params[Parameter Extraction]
        
        topo --> rebuild[Model Rebuilding]
        params --> |Weights & Biases| rebuild
        
        rebuild --> model[PyTorch Model]
        model --> validate[Validate with Example Input]
    end
```

This process is orchestrated by utilities in `utils.py` that call the appropriate components in sequence.

Sources: [README.md:109-194](), [utils.py:110-146]()

## Supported Compilers and Models

BTD supports multiple compilers and models:

| Compiler | Versions | Optimization Levels |
|----------|----------|---------------------|
| TVM      | 0.7, 0.8, 0.9.dev | O0, O3 |
| Glow     | 2020, 2021, 2022 | Default |

The system has been evaluated on various models:

- Vision models: ResNet18, VGG16, Inception V1, ShuffleNet V2, MobileNet, EfficientNet
- NLP models: FastText embedding

Sources: [README.md:42-46](), [operator_inference/AE/run_accuracy.py:4-9]()

## Prerequisites and Installation

BTD requires the following components:

- Ubuntu 18.04
- Python 3.6.9 or higher
- PyTorch 1.9.0 or higher
- Intel PIN 3.14
- Various Python packages including numpy, tqdm, etc.

The system contains both C++ components (PIN tools) and Python scripts.

Sources: [README.md:20-34](), [config.py:1-12]()

## Usage

To use BTD for decompiling a DNN executable:

1. Set up the PIN tool environment in `config.py`
2. Run the operator inference system to identify operator types
3. Decompile the executable to extract topology, dimensions, and parameters
4. Rebuild the model as a PyTorch network

The system provides evaluation scripts such as `op_infer_eval.sh` and `decompile_eval.sh` that demonstrate the process.

Sources: [README.md:85-109](), [config.py:1-12]()

## Output Format

BTD produces several output files:

1. `topo_list.json`: Network topology information
2. `meta_data.json`: Dimension information for each operator
3. Parameter files (e.g., `func_id.weights_id.json`, `func_id.biases_id.json`)

These files are used to reconstruct a functionally equivalent PyTorch model.

Sources: [README.md:112-194](), [utils.py:23-50]()

## Limitations and Challenges

BTD faces several challenges when decompiling optimized executables:

1. Operator fusion combines multiple operations, making them harder to separate
2. Memory layout optimizations change parameter storage patterns
3. Compiler-specific code patterns require different analysis strategies

The system uses specialized heuristics and machine learning techniques to overcome these challenges.

Sources: [README.md:5-14](), [explain.py:302-502]()

---

# Page: System Architecture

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

# Page: Core Decompilation Pipeline

# Core Decompilation Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [config.py](config.py)
- [decompile_eval.sh](decompile_eval.sh)
- [evaluation/fasttext_embedding_tvm_v07_O0/embedding_tvmO0_decompile.py](evaluation/fasttext_embedding_tvm_v07_O0/embedding_tvmO0_decompile.py)
- [evaluation/fasttext_embedding_tvm_v07_O0/embedding_tvmO0_rebuild.py](evaluation/fasttext_embedding_tvm_v07_O0/embedding_tvmO0_rebuild.py)
- [evaluation/resnet18_tvm_v07_O0/resnet18_tvm_O0_decompile.py](evaluation/resnet18_tvm_v07_O0/resnet18_tvm_O0_decompile.py)
- [evaluation/resnet18_tvm_v07_O0/resnet18_tvm_O0_rebuild.py](evaluation/resnet18_tvm_v07_O0/resnet18_tvm_O0_rebuild.py)
- [evaluation/shufflenet_tvm_v07_O0/shufflenet_tvm_O0_decompile.py](evaluation/shufflenet_tvm_v07_O0/shufflenet_tvm_O0_decompile.py)
- [evaluation/vgg16_tvm_v07_O0/vgg16_tvm_O0_decompile.py](evaluation/vgg16_tvm_v07_O0/vgg16_tvm_O0_decompile.py)
- [evaluation/vgg16_tvm_v07_O0/vgg16_tvm_O0_rebuild.py](evaluation/vgg16_tvm_v07_O0/vgg16_tvm_O0_rebuild.py)
- [explain.py](explain.py)
- [mem_slices.py](mem_slices.py)
- [pin_tools.py](pin_tools.py)
- [se_engine.py](se_engine.py)
- [trace_filter.py](trace_filter.py)
- [utils.py](utils.py)

</details>



The Core Decompilation Pipeline is the central part of the BTD (Binary-to-DNN) system that transforms compiled deep neural network executables back into their model specifications. This page explains the key stages of the pipeline and how they work together to recover model structure and parameters. For information about the operator inference system that identifies specific DNN operations, see [Operator Inference System](#2.2).

## Pipeline Overview

The decompilation pipeline consists of five primary stages that work together to progressively extract information from compiled DNN executables:

```mermaid
flowchart TD
    subgraph "Core Decompilation Pipeline"
        direction TB
        
        input["DNN Executable"] --> inst[Dynamic Instrumentation]
        inst --> trace[Trace Filtering]
        trace --> symbolic[Symbolic Execution]
        symbolic --> shape[Shape Recovery]
        shape --> param[Parameter Extraction]
        
        inst -. "uses" .-> pin[PIN Tools]
        trace -. "uses" .-> taint[Reverse Taint Analysis]
        symbolic -. "uses" .-> se[Lightweight SymEx Engine]
        shape -. "uses" .-> heuristics[Layer-specific Heuristics]
        
        output1["Network Topology"]
        output2["Layer Dimensions"]
        output3["Weight Parameters"]
        
        shape --> output1
        shape --> output2
        param --> output3
    end
```

Sources: [utils.py:60-100](), [decompile_eval.sh:1-50]()

## 1. Dynamic Instrumentation

Dynamic instrumentation involves using Intel PIN to observe and record the execution of the DNN binary as it processes an input. This stage captures two key types of information:

1. **Function call traces** - Records which functions are called during inference, establishing the sequence of operations.
2. **Memory access patterns** - Captures memory reads and writes that indicate data flow between layers.

```mermaid
flowchart LR
    subgraph "Dynamic Instrumentation"
        direction TB
        
        bin["DNN Binary"] --> pin_tool["PIN Tool"]
        input_data["Input Data"] --> pin_tool
        addr_list["Target Addresses"] --> pin_tool
        
        pin_tool --> func_trace["Function Call Trace"]
        pin_tool --> mem_trace["Memory Access Logs"]
        
        subgraph "PIN Tools"
            direction TB
            call_trace["FunCallTrace
            Function call tracing"]
            
            inst_trace["InstTrace
            Instruction tracing"]
            
            mem_read["MemoryRead
            Memory read logging"]
            
            mem_write["MemoryWrite
            Memory write logging"]
        end
    end
```

Dynamic instrumentation uses PIN tools to observe how the compiled binary interacts with memory during execution. The key functions used include:

- `func_call_trace()` - Traces function calls in TVM binaries
- `fun_call_rdi_rsi()` - Traces function calls in Glow binaries
- `fused_rdi()` - Traces function calls in fused TVM operator functions
- `inst_trace_log()` - Logs detailed instruction execution
- `mem_read_log()` - Logs memory read operations
- `mem_write_log()` - Logs memory write operations

Sources: [pin_tools.py:50-79](), [pin_tools.py:119-278](), [utils.py:110-130]()

## 2. Trace Filtering

The raw execution traces produced by dynamic instrumentation are typically very large and contain many instructions not directly relevant to understanding the DNN structure. The trace filtering phase applies reverse taint analysis to identify the instructions that contribute to computing the output values.

```mermaid
flowchart TD
    subgraph "Trace Filtering Process"
        direction TB
        
        input["Raw Execution Trace"] --> reverse["Reverse Trace Log"]
        reverse --> rand["Random Target Selection"]
        rand --> rtaint["Reverse Taint Analysis"]
        rtaint --> filtered["Filtered Trace"]
        
        subgraph "Taint State"
            t_regs["Tainted Registers"]
            t_mems["Tainted Memory Locations"]
        end
        
        rtaint <--> t_regs
        rtaint <--> t_mems
    end
```

The trace filtering component:

1. Reverses the execution trace to enable backward analysis
2. Randomly selects output addresses to use as initial taint sources
3. Propagates taint backward through registers and memory accesses
4. Preserves only instructions that affect the computation of outputs

Key functions and processes:

- `get_trace()` - Main trace filtering orchestration function
- `before_taint()` - Prepares traces for reverse taint analysis
- `reverse_trace()` - Reverses instruction order
- `reverse_taint()` - Performs backward taint propagation
- `handle_inst()` - Decides if an instruction should be kept based on taint rules

Sources: [trace_filter.py:30-70](), [trace_filter.py:146-420](), [utils.py:72-80]()

## 3. Symbolic Execution

After filtering the trace to the relevant instructions, the system applies symbolic execution to understand how each layer's calculations are performed. This lightweight symbolic execution tracks mathematical operations between inputs and outputs to generate expressions that describe the computation.

```mermaid
flowchart LR
    subgraph "Symbolic Execution Engine"
        direction TB
        
        input["Filtered Trace"] --> sym_exec["Lightweight SymEx"]
        
        subgraph "State Tracking"
            direction TB
            reg_state["Register State"]
            mem_state["Memory State"]
            xmm_regs["XMM/YMM Registers State"]
        end
        
        sym_exec <--> reg_state
        sym_exec <--> mem_state
        sym_exec <--> xmm_regs
        
        sym_exec --> sym_expr["Symbolic Expressions"]
    end
```

The symbolic execution engine:

1. Processes instructions from the filtered trace sequentially
2. Maintains symbolic expressions for register and memory locations
3. Handles various instruction types including arithmetic, memory operations, and vector instructions
4. Produces symbolic expressions that describe computations

Key functions:

- `lightweight_SymEx()` - Main symbolic execution function
- `handle_*()` functions - Process different types of instructions (e.g., `handle_mov()`, `handle_add()`, etc.)
- `get_sym_val()` - Retrieves symbolic value from registers or memory
- `set_sym_val()` - Updates symbolic values after operations

Sources: [se_engine.py:169-336](), [utils.py:487-528]()

## 4. Shape Recovery

The shape recovery stage applies heuristics to the symbolic expressions to infer the dimensions of each layer's inputs, weights, and outputs. Different layer types (convolution, dense, pooling, etc.) require specialized analysis techniques.

```mermaid
flowchart TD
    subgraph "Shape Recovery"
        direction TB
        
        input["Symbolic Expressions"] --> read_regions["Memory Read Regions"]
        input --> write_regions["Memory Write Regions"]
        
        read_regions --> heuristics["Layer-specific Heuristics"]
        write_regions --> heuristics
        
        subgraph "Layer Type Handlers"
            conv["explain_tvm_conv2d_result()
            explain_glow_conv2d_result()"]
            
            dense["explain_tvm_dense_result()
            explain_glow_dense_result()"]
            
            pool["explain_tvm_maxpool_result()
            explain_tvm_avgpool_result()"]
            
            other["Other operator handlers"]
        end
        
        heuristics --> |"Select appropriate handler"| Layer Type Handlers
        
        Layer Type Handlers --> shapes["Layer Shapes"]
    end
```

The shape recovery component:

1. Analyzes memory access patterns to identify input, weight, and output regions
2. Applies specialized heuristics based on layer type
3. Uses expressions from symbolic execution to understand relationships between dimensions
4. Handles various layer types including convolution, dense/fully-connected, pooling, normalization, etc.

Key functions:

- `recover_shape_tvm()` and `recover_shape()` - Main shape recovery functions for TVM and Glow
- `explain_tvm_conv2d_result()` - Infers shapes for TVM convolution layers
- `explain_tvm_dense_result()` - Infers shapes for TVM dense/fully-connected layers
- `explain_glow_conv2d_result()` - Infers shapes for Glow convolution layers
- `handle_all_conv()` - Orchestrates shape recovery for all layers

Sources: [utils.py:534-790](), [explain.py:308-502](), [explain.py:572-695]()

## 5. Parameter Extraction

The final stage extracts actual weight values from the binary, using the shape information recovered in the previous step.

```mermaid
flowchart LR
    subgraph "Parameter Extraction"
        direction TB
        
        shapes["Layer Shapes"] --> dump_points["Identify Dump Points"]
        dump_points --> extract["Extract Parameters"]
        extract --> transform["Transform to Correct Format"]
        transform --> save["Save Parameters as JSON"]
        
        dump_points --> |"uses"| mem_dump["MemoryDump PIN Tool"]
    end
```

The parameter extraction process:

1. Determines memory addresses where weights and biases are stored
2. Uses PIN tools to dump memory contents at identified locations
3. Transforms raw memory into correct numerical formats
4. Reshapes the parameters according to the recovered dimensions
5. Saves parameters to JSON files for rebuilding

Key functions:

- `extract_params_tvm()` - Extracts parameters from TVM models
- `extract_params_glow()` - Extracts parameters from Glow models
- `dump_dwords()` - Uses PIN to dump memory at specific addresses
- `convert_dwords2float()` - Converts raw memory to floating-point values

Sources: [utils.py:790-850](), [pin_tools.py:309-350]()

## Decompiler Execution Flow

The following diagram shows the complete execution flow of the core decompilation pipeline, illustrating how the above components interact:

```mermaid
sequenceDiagram
    participant Script as "Decompilation Script"
    participant Utils as "utils.py"
    participant PinTools as "pin_tools.py"
    participant TraceFilter as "trace_filter.py"
    participant SymEx as "se_engine.py"
    participant Explain as "explain.py"
    participant MemSlices as "mem_slices.py"
    
    Script->>Utils: Start decompilation
    Utils->>PinTools: get_funcs_trace()
    PinTools-->>Utils: Function call trace
    
    Utils->>Utils: print_layer_label_tvm()/print_input_id()
    Note over Utils: Build initial computational graph
    
    loop For each layer function
        Utils->>TraceFilter: get_trace()
        TraceFilter->>PinTools: log_trace()
        PinTools-->>TraceFilter: Raw trace
        TraceFilter->>TraceFilter: reverse_trace()
        TraceFilter->>TraceFilter: reverse_taint()
        TraceFilter-->>Utils: Filtered trace
        
        Utils->>SymEx: generate_symbolic_expression()
        SymEx-->>Utils: Symbolic expressions
        
        Utils->>PinTools: mem_read_log()/mem_write_log()
        PinTools-->>Utils: Memory access logs
        Utils->>MemSlices: memory_slices()
        MemSlices-->>Utils: Memory regions
        
        Utils->>Explain: Layer-specific explain function
        Explain-->>Utils: Layer shapes
    end
    
    Utils->>PinTools: dump_dwords()
    PinTools-->>Utils: Raw parameters
    Utils->>Utils: Convert and reshape parameters
    
    Utils->>Script: Return metadata and parameters
    Script->>Script: Save to JSON files
```

Sources: [utils.py:60-794](), [evaluation/resnet18_tvm_v07_O0/resnet18_tvm_O0_decompile.py:37-195]()

## Compiler Support

The decompilation pipeline adapts to the target compiler by using different instrumentation methods and heuristics:

| Compiler | Function Call Tracing | Memory Access Analysis | Shape Recovery |
|----------|------------------------|---------------------|---------------|
| TVM      | `func_call_trace()` or `fused_rdi()` | Relies on TVM's predictable memory layout | `recover_shape_tvm()` |
| Glow     | `fun_call_rdi_rsi()` | Handles Glow's implicit padding | `recover_shape()` |
| NNFusion | Custom PIN tools like `nnfusion_conv()` | Similar to TVM approach | Custom handlers |

The system handles compiler-specific characteristics such as:

- TVM's use of specialized fused operators
- Glow's implicit padding in convolution layers
- Different register usage patterns across compilers
- Varying memory layouts for parameters

Sources: [utils.py:110-130](), [utils.py:599-646](), [utils.py:713-789]()

## Output Format

The decompilation pipeline produces three main types of outputs:

1. **Network Topology** (`topo_list.json`): Describes connections between layers
2. **Layer Metadata** (`meta_data.json`): Contains layer types and dimensions
3. **Layer Parameters** (individual JSON files): Contains weights and biases

These outputs provide all the information needed to rebuild a working neural network with the same functionality as the original compiled model.

Sources: [utils.py:22-50](), [evaluation/resnet18_tvm_v07_O0/resnet18_tvm_O0_decompile.py:191-192]()

---

# Page: Operator Inference System

# Operator Inference System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [op_infer_eval.sh](op_infer_eval.sh)
- [operator_inference/README.md](operator_inference/README.md)
- [operator_inference/data_loader.py](operator_inference/data_loader.py)
- [operator_inference/models.py](operator_inference/models.py)
- [operator_inference/utils.py](operator_inference/utils.py)

</details>



## Purpose and Scope

The Operator Inference System is a critical component of the BTD (DNN Executables Decompiler) that identifies operator types from disassembled code of compiled neural network functions. It employs attention-based machine learning models to recognize common DNN operations (e.g., Convolution, ReLU, BatchNorm) in binary code compiled by different frameworks like TVM and Glow. This page documents the architectural components, data processing pipeline, model architecture, and usage of the system.

For information about how this system integrates with the full decompilation pipeline, see [Core Decompilation Pipeline](#2.1).

## System Architecture Overview

The Operator Inference System follows a machine learning approach to recognize patterns in disassembled code and predict the corresponding DNN operator type.

```mermaid
flowchart TD
    subgraph "Operator Inference Pipeline"
        direction LR
        
        assembly["Disassembled Function Code"] --> preprocessing["Preprocessing"]
        preprocessing --> tokenization["Tokenization & BPE Encoding"]
        tokenization --> dataset["OPSeqDataset"]
        dataset --> dataloader["DataLoader"]
        dataloader --> model["AttentionModel"]
        model --> prediction["Operator Type Prediction"]
    end
```

Sources: [operator_inference/README.md:1-33](), [operator_inference/data_loader.py:1-104](), [operator_inference/models.py:1-95]()

The system consists of several key components:

1. **Data Processing** - Handles preprocessing of assembly code and converts it into tokenized sequences
2. **Dataset and DataLoader** - Manages the loading and batching of preprocessed data
3. **Attention Model** - A neural network that uses attention mechanisms to recognize patterns in assembly code
4. **Inference Engine** - Handles prediction of operator types from disassembled code

## Data Processing Pipeline

```mermaid
flowchart LR
    subgraph "Data Processing Flow"
        direction TB
        raw["Raw Assembly Code"] --> bpe["BPE Tokenization"]
        bpe --> vocab["Vocabulary Mapping"]
        vocab --> padding["Sequence Padding"]
        padding --> indexing["Token Indexing"]
        indexing --> batching["Batch Creation"]
    end
```

Sources: [operator_inference/data_loader.py:19-103](), [operator_inference/utils.py:10-17]()

### BPE Encoding

The system uses Byte-Pair Encoding (BPE) to tokenize assembly code into subword units. This helps manage vocabulary size and handle unseen tokens.

```mermaid
flowchart TD
    subgraph "BPE Process"
        direction LR
        
        code["Assembly Code"] --> bpe_tokenizer["fastBPE Tokenizer"]
        bpe_tokenizer --> subwords["Subword Tokens"]
        
        codesPath["BPE Codes Path"] --> bpe_tokenizer
    end
```

Sources: [operator_inference/utils.py:10-17](), [operator_inference/README.md:34-36]()

### Dataset Structure

The `OPSeqDataset` class handles:
- Loading disassembled code files
- Applying BPE tokenization
- Converting tokens to numerical indices
- Padding sequences to uniform length
- Associating samples with their operator type labels

The dataset structure maintains:
- Word dictionaries mapping tokens to indices
- Label dictionaries mapping operator types to indices
- Padded token sequences for model input

Sources: [operator_inference/data_loader.py:19-103]()

## Model Architecture

The Operator Inference System uses an attention-based neural network model to recognize patterns in assembly code and predict the corresponding operator type.

```mermaid
flowchart TB
    subgraph "AttentionModel Architecture"
        direction TB
        
        input["Input Sequence"] --> embedding["Word Embeddings"]
        embedding --> lstm["LSTM Layer"]
        lstm --> attention["Attention Mechanism"]
        lstm --> |"final_state"| attention
        attention --> output["Output Layer"]
        output --> sigmoid["Sigmoid Activation"]
    end
```

Sources: [operator_inference/models.py:8-95]()

### Attention Mechanism

The attention mechanism in the model works by:
1. Processing assembly code sequences through an LSTM
2. Computing attention weights for each token in the sequence
3. Creating a context vector by weighting the LSTM outputs
4. Passing the context vector through a classification layer

This allows the model to focus on the most relevant parts of the assembly code when making predictions about operator types.

Sources: [operator_inference/models.py:29-56]()

## Training and Inference

### Training Process

The system supports training on labeled datasets of disassembled DNN operator functions. The training process involves:

1. Loading preprocessed assembly code and operator labels
2. Training the attention model to recognize patterns
3. Saving model checkpoints for later inference

Sources: [operator_inference/README.md:45-56]()

### Inference Process

For inference, the system:

1. Loads a pre-trained model for a specific compiler configuration
2. Processes new disassembled functions through the tokenization pipeline
3. Applies the model to predict operator types
4. Outputs predictions in a standardized format

```mermaid
flowchart TD
    subgraph "Inference Pipeline"
        direction LR
        
        input["Disassembled Function"] --> preprocess["Preprocessing & Tokenization"]
        preprocess --> model["Trained AttentionModel"]
        model --> softmax["Prediction Scores"]
        softmax --> argmax["Operator Type Prediction"]
        argmax --> output["JSON Output"]
    end
```

Sources: [operator_inference/README.md:58-71](), [op_infer_eval.sh:6-27]()

## Supported Compiler Configurations

The Operator Inference System supports multiple compiler configurations, each requiring a specialized model due to variations in the assembly code patterns:

| Compiler | Version | Optimization Level | Model Configuration |
|----------|---------|-------------------|---------------------|
| TVM      | 0.7     | O0                | TVM_v0.7_O0        |
| TVM      | 0.7     | O3                | TVM_v0.7_O3        |
| TVM      | 0.8     | O0                | TVM_v0.8_O0        |
| TVM      | 0.8     | O3                | TVM_v0.8_O3        |
| TVM      | 0.9.dev | O0                | TVM_v0.9.dev_O0    |
| TVM      | 0.9.dev | O3                | TVM_v0.9.dev_O3    |
| Glow     | 2020    | -                 | GLOW_2020          |
| Glow     | 2021    | -                 | GLOW_2021          |
| Glow     | 2022    | -                 | GLOW_2022          |

Sources: [op_infer_eval.sh:6-25](), [operator_inference/README.md:63-71]()

## Execution and Evaluation

The Operator Inference System can be evaluated using the `op_infer_eval.sh` script, which runs inference across different compiler configurations:

```bash
python3 main.py --training 0 --exp_name <CONFIG> --setting <CONFIG> --compiler <COMPILER>
```

Where:
- `--training 0` indicates inference mode (vs. training mode)
- `--exp_name` specifies the trained model to use
- `--setting` specifies the compiler configuration to test
- `--compiler` is either "TVM" or "GLOW"

The evaluation script produces accuracy metrics for each supported compiler configuration, helping identify strengths and limitations of the inference system.

Sources: [op_infer_eval.sh:1-28](), [operator_inference/README.md:75-98]()

## Files and Folder Structure

```mermaid
flowchart LR
    subgraph "Operator Inference Directory Structure"
        direction TB
        
        root["operator_inference/"] --- data["data/"]
        root --- output["output/"]
        root --- main["main.py"]
        root --- models["models.py"]
        root --- engine["engine.py"]
        root --- dataloader["data_loader.py"]
        root --- utils["utils.py"]
        
        data --- bpe["bpe/"]
        data --- dataset["dataset/"]
        data --- index["index/"]
        data --- label["label/"]
        data --- vocab["vocab/"]
        
        output --- tvm["TVM_*/"]
        output --- glow["GLOW_*/"]
    end
```

Sources: [operator_inference/README.md:4-32]()

The organization follows a clear structure:
- `data/` - Contains datasets, vocabulary, BPE codes, and label mappings
- `output/` - Stores trained models for different compiler configurations
- Python files - Implement the core functionality of the system

---

# Page: Pin Tools

# Pin Tools

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [MyPinTool/FunCallRdx.cpp](MyPinTool/FunCallRdx.cpp)
- [MyPinTool/FunCallTrace.cpp](MyPinTool/FunCallTrace.cpp)
- [MyPinTool/FusedRdi.cpp](MyPinTool/FusedRdi.cpp)
- [MyPinTool/GetFloat.cpp](MyPinTool/GetFloat.cpp)
- [MyPinTool/InstTrace.cpp](MyPinTool/InstTrace.cpp)
- [MyPinTool/LocateData.cpp](MyPinTool/LocateData.cpp)
- [MyPinTool/MemoryDump.cpp](MyPinTool/MemoryDump.cpp)
- [MyPinTool/MemoryDump_2.cpp](MyPinTool/MemoryDump_2.cpp)
- [MyPinTool/MemoryDump_3.cpp](MyPinTool/MemoryDump_3.cpp)
- [MyPinTool/MemoryRead.cpp](MyPinTool/MemoryRead.cpp)
- [MyPinTool/MemoryWrite.cpp](MyPinTool/MemoryWrite.cpp)
- [MyPinTool/makefile](MyPinTool/makefile)
- [MyPinTool/makefile.rules](MyPinTool/makefile.rules)

</details>



This page documents the Intel PIN-based dynamic binary instrumentation tools used in the BTD system. These tools are essential for capturing instruction traces, memory access patterns, and register values during program execution, providing critical data for the decompilation pipeline.

## Introduction

The Pin Tools in the BTD system are specialized C++ applications built on top of Intel's PIN framework for dynamic binary instrumentation. They enable precise monitoring and analysis of compiled DNN executables without modifying the source code or requiring recompilation.

These tools serve as the foundation for the dynamic analysis phase of the decompilation process, capturing execution traces that are later processed by the trace filtering and symbolic execution components detailed in [Core Decompilation Pipeline](#2.1).

Sources: [MyPinTool/InstTrace.cpp](), [MyPinTool/MemoryDump.cpp]()

## Pin Tool Architecture

The Pin Tools in BTD follow a consistent architecture pattern based on the Intel PIN instrumentation framework:

```mermaid
flowchart TB
    subgraph "PIN Tool Architecture"
        direction TB
        
        input["Target DNN Executable"] --> pin["Intel PIN Framework"]
        pin --> instrument["Instrumentation Logic"]
        
        subgraph "Tool Components"
            direction LR
            
            config["Command Line Configuration
            -start/end addresses
            -output files
            -filtering options"]
            
            callbacks["Instrumentation Callbacks
            -Instruction
            -MemoryRead
            -MemoryWrite"] 
            
            analysis["Analysis Functions
            -Dump
            -Record
            -Process"]
            
            output["Trace Files
            -Instruction traces
            -Memory access logs
            -Register values"]
        end
        
        instrument --> config
        instrument --> callbacks
        callbacks --> analysis
        analysis --> output
    end
```

Each PIN tool implements specific instrumentation functions that are called by the PIN framework during program execution. The tools share a common structure:

1. **Command-line configuration**: Parameters defined using `KNOB` objects
2. **Instrumentation callback**: The `Instruction()` function that's called for each instruction
3. **Analysis routines**: Functions like `RecordMemRead()` that get invoked during execution 
4. **Initialization/finalization**: `main()` and `Fini()` functions for setup and cleanup

Sources: [MyPinTool/InstTrace.cpp:20-45](), [MyPinTool/MemoryDump.cpp:31-44]()

## Core PIN Tools

The BTD system includes several specialized PIN tools for different aspects of dynamic analysis:

### Instruction Tracing Tool (InstTrace)

The instruction tracing tool captures a detailed log of instruction execution, including instruction addresses, disassembly, memory operations, and register values.

```mermaid
flowchart LR
    subgraph "InstTrace"
        direction TB
        
        config["Configuration
        -start/end_addr
        -early_stop
        -xmm_only_flag"] --> trace["Instruction Tracing"]
        
        trace --> ins["Record Instructions"]
        trace --> memread["Record Memory Reads"]
        trace --> memwrite["Record Memory Writes"]
        trace --> aftercall["Record Register Values
        After Calls"]
        
        ins --> output["Trace Output
        Format: addr: instruction
                R/W: mem_addr: size
                M: memory_value"]
        memread --> output
        memwrite --> output
        aftercall --> output
    end
```

Key features:
- Filtering by address range (`start_addr` to `end_addr`)
- Optional XMM/YMM register instruction filtering
- Memory access recording with values
- Register value capture after function calls

Sources: [MyPinTool/InstTrace.cpp:63-107]()

### Memory Analysis Tools

These tools focus on analyzing memory operations during program execution:

#### Memory Dump Tool

```mermaid
flowchart TD
    subgraph "MemoryDump"
        direction TB
        
        config["Configuration
        -dump_addr
        -length
        -dump_point
        -reg_num"] --> dump["Memory Dumping"]
        
        dump --> registers["Register Selection
        RDI/RSI/RDX/RCX/R8/R9"] 
        
        registers --> printdword["Print Memory Contents
        as 32-bit values"]
        
        printdword --> output["Dump Output File"]
    end
```

This tool dumps memory contents at specific execution points, extracting data from memory addresses stored in specified registers.

Sources: [MyPinTool/MemoryDump.cpp:50-86]()

#### Memory Write Tracking Tool

Tracks and logs memory write operations within a specified address range.

```mermaid
flowchart LR
    subgraph "MemoryWrite"
        direction TB
        
        config["Configuration
        -start_addr
        -end_addr
        -early_stop"] --> instrument["Instrument Instructions"]
        
        instrument --> memwrite["Monitor Memory Writes"]
        
        memwrite --> filter["Filter Stack vs. Heap
        (stack_border check)"]
        
        filter --> log["Log Non-Stack Writes
        addr,size"]
    end
```

Sources: [MyPinTool/MemoryWrite.cpp:79-99]()

### Function Call Analysis Tools

These tools focus on extracting parameter and register values during function calls:

#### Function Call Register Tool

```mermaid
flowchart TB
    subgraph "FunCallRdx"
        direction TB
        
        config["Configuration
        -o (output file)
        -addrs_file (target addresses)"] --> instrument["Instrument Target Addresses"]
        
        instrument --> dump["Dump Register Values"]
        
        dump --> format["Format and Output
        RDX Register Array Values
        as 4 consecutive values"]
        
        format --> output["Output File"]
    end
```

This tool extracts values from the RDX register at specific addresses, typically used to capture weight arrays or other parameters during function calls.

Sources: [MyPinTool/FunCallRdx.cpp:28-44]()

## Configuration and Usage

The PIN tools are configured through command-line parameters using PIN's KNOB mechanism:

```
$ pin -t /path/to/InstTrace.so -o output.trace -start 0x422860 -end 0x424b6a -xmm_only 1 -- ./dnn_executable
```

Common configuration parameters:

| Parameter | Description | Example |
|-----------|-------------|---------|
| o | Output file path | -o trace.out |
| start | Start address for instrumentation | -start 0x422860 |
| end | End address for instrumentation | -end 0x424b6a |
| early_stop | Address to stop instrumentation early | -early_stop 0x423000 |
| dump_addr | Memory address to dump | -dump_addr 0x7fff1234 |
| length | Length of memory to dump (in dwords) | -length 128 |
| dump_point | Instruction address at which to dump memory | -dump_point 0x422900 |
| reg_num | Register to extract address from (-1=RDI, 0=RSI, 1=RDX, 2=RCX, 3=R8, 4=R9) | -reg_num 1 |
| xmm_only | Only trace XMM/YMM register operations (1=enabled) | -xmm_only 1 |
| addrs_file | File containing addresses to instrument | -addrs_file addrs.txt |

Sources: [MyPinTool/InstTrace.cpp:23-37](), [MyPinTool/MemoryDump.cpp:30-44](), [MyPinTool/FunCallRdx.cpp:17-21]()

## Trace Format and Integration

The trace data produced by the PIN tools follows a consistent format that can be processed by the trace filtering and symbolic execution components of BTD:

```
<instruction_address>: <instruction_disassembly>
R/W: <memory_address>: <size_in_bytes>
M: <memory_value>
```

Example:
```
0x422960: movss xmm0, dword ptr [rax + 0x10]
R: 0x7fff1234: 4
M: 0x3f800000
```

This trace data is processed by the trace filtering component to identify relevant instructions for symbolic execution, which then reconstructs the semantic meaning of DNN operations.

Sources: [MyPinTool/InstTrace.cpp:54-107]()

## Building Pin Tools

PIN tools in the BTD system are built using the makefile structure provided by Intel PIN:

```mermaid
flowchart LR
    subgraph "Build Process"
        direction TB
        
        source["PIN Tool Source
        (.cpp files)"] --> makefile["makefile & 
        makefile.rules"]
        
        makefile --> build["PIN Build System"]
        
        build --> tool["Compiled PIN Tool
        (.so shared library)"]
    end
```

The build process uses two key files:
- `makefile`: Links to the PIN configuration
- `makefile.rules`: Defines the specific tools to build

To build a new tool, add it to the `TEST_TOOL_ROOTS` variable in `makefile.rules`.

Sources: [MyPinTool/makefile](), [MyPinTool/makefile.rules:20]()

## Integration with the Decompilation Pipeline

The PIN tools are integrated into the broader BTD decompilation pipeline as follows:

```mermaid
flowchart TB
    subgraph "PIN Tools in BTD Pipeline"
        direction TB
        
        binary["DNN Executable"] --> pintools["PIN Tools
        InstTrace, MemoryDump, 
        MemoryWrite, FunCallRdx"]
        
        pintools --> traces["Execution Traces"]
        
        traces --> filter["Trace Filtering
        (trace_filter.py)"]
        
        filter --> se["Symbolic Execution
        (se_engine.py)"]
        
        se --> shapes["Shape Recovery
        (explain.py)"]
        
        shapes --> rebuild["Model Rebuilding"]
    end
```

The PIN tools provide the raw execution data that feeds into the next stages of analysis, enabling the extraction of network topology, dimensions, and parameters from the compiled binary.

Sources: [MyPinTool/InstTrace.cpp](), [MyPinTool/MemoryDump.cpp]()

---

# Page: Model Rebuilding

# Model Rebuilding

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [decompile_eval.sh](decompile_eval.sh)
- [evaluation/fasttext_embedding_tvm_v07_O0/embedding_tvmO0_decompile.py](evaluation/fasttext_embedding_tvm_v07_O0/embedding_tvmO0_decompile.py)
- [evaluation/fasttext_embedding_tvm_v07_O0/embedding_tvmO0_rebuild.py](evaluation/fasttext_embedding_tvm_v07_O0/embedding_tvmO0_rebuild.py)
- [evaluation/fasttext_embedding_tvm_v07_O3/embedding_tvmO3_decompile.py](evaluation/fasttext_embedding_tvm_v07_O3/embedding_tvmO3_decompile.py)
- [evaluation/fasttext_embedding_tvm_v07_O3/embedding_tvmO3_rebuild.py](evaluation/fasttext_embedding_tvm_v07_O3/embedding_tvmO3_rebuild.py)
- [evaluation/resnet18_tvm_v07_O0/resnet18_tvm_O0_decompile.py](evaluation/resnet18_tvm_v07_O0/resnet18_tvm_O0_decompile.py)
- [evaluation/resnet18_tvm_v07_O0/resnet18_tvm_O0_rebuild.py](evaluation/resnet18_tvm_v07_O0/resnet18_tvm_O0_rebuild.py)
- [evaluation/resnet18_tvm_v07_O3/resnet18_tvm_O3_decompile.py](evaluation/resnet18_tvm_v07_O3/resnet18_tvm_O3_decompile.py)
- [evaluation/resnet18_tvm_v07_O3/resnet18_tvm_O3_rebuild.py](evaluation/resnet18_tvm_v07_O3/resnet18_tvm_O3_rebuild.py)
- [evaluation/shufflenet_tvm_v07_O0/shufflenet_tvm_O0_decompile.py](evaluation/shufflenet_tvm_v07_O0/shufflenet_tvm_O0_decompile.py)
- [evaluation/vgg16_tvm_v07_O0/vgg16_tvm_O0_decompile.py](evaluation/vgg16_tvm_v07_O0/vgg16_tvm_O0_decompile.py)
- [evaluation/vgg16_tvm_v07_O0/vgg16_tvm_O0_rebuild.py](evaluation/vgg16_tvm_v07_O0/vgg16_tvm_O0_rebuild.py)
- [evaluation/vgg16_tvm_v07_O3/vgg16_tvm_O3_decompile.py](evaluation/vgg16_tvm_v07_O3/vgg16_tvm_O3_decompile.py)
- [evaluation/vgg16_tvm_v07_O3/vgg16_tvm_O3_rebuild.py](evaluation/vgg16_tvm_v07_O3/vgg16_tvm_O3_rebuild.py)

</details>



This page documents the model rebuilding component of the BTD system, which transforms the decompiled model specifications into functional PyTorch models. The rebuilding process is the final stage of the DNN decompilation pipeline, taking the extracted network structure, dimensions, and parameters to construct a neural network that replicates the functionality of the original compiled executable.

For information about the decompilation process that precedes model rebuilding, see [Core Decompilation Pipeline](#2.1).

## Process Overview

The model rebuilding component takes the outputs of the decompilation process (network topology, layer shapes, and extracted parameters) and constructs a PyTorch model that functionally matches the original compiled DNN. The rebuilt model can then be used for inference, fine-tuning, or analysis.

```mermaid
flowchart LR
    subgraph "Model Rebuilding Process"
        direction TB
        
        input1["topo_list.json
        Network Topology"]
        input2["meta_data.json
        Layer Specifications"]
        input3["params_*.json
        Model Parameters"]
        
        reconst["PyTorch Model Construction"]
        
        input1 --> reconst
        input2 --> reconst
        input3 --> reconst
        
        reconst --> model["Functional PyTorch Model"]
    end
```

Sources: [evaluation/resnet18_tvm_v07_O0/resnet18_tvm_O0_rebuild.py]()

## Input Specifications

The model rebuilding process requires three types of inputs:

1. **Network Topology** (`topo_list.json`): Defines the computational graph structure, specifying how layers are connected.
2. **Layer Specifications** (`meta_data.json`): Contains information about each layer, including type (e.g., Conv2d, Linear), dimensions, and configuration parameters like stride and padding.
3. **Model Parameters** (`*.params_*.json`): Contains the weights, biases, and other parameters for each layer extracted from the binary.

### Network Topology Format

The network topology is represented as a list of connections between layers, with each entry containing information about inputs and outputs.

```mermaid
classDiagram
    class TopologyNode {
        layer_id: int
        function_name: string
        operation_type: string
        input_nodes: list[int]
    }
```

### Layer Specifications Format

Layer specifications include detailed information about each layer's configuration.

```mermaid
classDiagram
    class LayerMetadata {
        function_name: string
        shape_info: tuple
        dump_point: address
        layer_type: string
        padding: int
        stride: int
        param_index: int
    }
```

Sources: [evaluation/resnet18_tvm_v07_O0/resnet18_tvm_O0_decompile.py]()

## Parameter Loading

The extracted parameters are stored in JSON files and loaded into the PyTorch model during reconstruction. The system includes utility functions to read the parameters from JSON and apply them to the appropriate PyTorch modules.

```mermaid
flowchart LR
    subgraph "Parameter Loading Process"
        direction TB
        
        json["JSON Parameter Files"] --> read["read_json()"]
        read --> tensor["PyTorch Tensor"]
        tensor --> apply["set_weights()/set_biases()"]
        apply --> module["PyTorch Module"]
    end
```

Key utility functions for parameter loading:

1. `read_json()`: Loads parameter data from JSON files
2. `set_weights()`: Applies weights to a PyTorch module
3. `set_biases()`: Applies biases to a PyTorch module

Example from code:
```python
def read_json(json_path: str):
    with open(json_path, 'r') as f:
        j_txt = f.read()
        list_obj = json.loads(s=j_txt)
        arr_obj = np.array(list_obj, dtype=np.float32)
        tensor_obj = torch.from_numpy(arr_obj)
        return tensor_obj

def set_weights(module: nn.modules, json_path: str):
    w = read_json(json_path)
    module.weight = torch.nn.Parameter(w)

def set_biases(module: nn.modules, json_path: str):
    w = read_json(json_path)
    w = w.reshape(w.shape[1])
    module.bias = torch.nn.Parameter(w)
```

Sources: [evaluation/resnet18_tvm_v07_O0/resnet18_tvm_O0_rebuild.py:10-29](), [evaluation/vgg16_tvm_v07_O3/vgg16_tvm_O3_rebuild.py:8-27]()

## Architecture Construction

The model architecture is reconstructed by creating PyTorch modules for each layer according to the specifications in the metadata. Different network architectures require specialized handling:

### Convolutional Networks (ResNet, VGG)

For convolutional networks like ResNet and VGG, the system creates a sequence of layers including convolutions, pooling, normalization, and fully connected layers.

```mermaid
flowchart TB
    subgraph "ResNet Reconstruction"
        direction TB
        
        meta["meta_data.json"] --> layers["Create Layer Objects"]
        topo["topo_list.json"] --> forward["Implement Forward Pass"]
        params["params_*.json"] --> weights["Set Weights and Biases"]
        
        layers --> nn_modules["nn.ModuleList"]
        forward --> forward_func["forward() Function"]
        weights --> nn_modules
        
        nn_modules --> model["ResNet Model"]
        forward_func --> model
    end
```

ResNet requires special handling of residual connections in the forward pass, as seen in this simplified example:

```python
def forward(self, x):
    length = len(self.net)
    input_list = [[0], [1], [2], [3], [4, 5], ...]  # Defines layer connections
    out = [x for i in range(length)]
    for i in range(length):
        if i == 0:
            out[i] = self.net[i](x)
        elif len(input_list[i]) == 1:
            out[i] = self.net[i](out[input_list[i][0]])
        elif len(input_list[i]) == 2:
            idx_0 = input_list[i][0]
            idx_1 = input_list[i][1]
            out[i] = self.net[i](out[idx_0] + out[idx_1])  # Residual connection
    return out[length-1]
```

Sources: [evaluation/resnet18_tvm_v07_O0/resnet18_tvm_O0_rebuild.py:55-294](), [evaluation/resnet18_tvm_v07_O3/resnet18_tvm_O3_rebuild.py:55-215]()

### Text Embedding Models (FastText)

For embedding models like FastText, the system creates specialized architectures with embedding layers and appropriate pooling operations.

```mermaid
flowchart TB
    subgraph "FastText Reconstruction"
        direction TB
        
        meta["meta_data.json"] --> embedding["Create Embedding Layer"]
        meta --> pool["Create Pooling Layer"]
        meta --> fc["Create Linear Layer"]
        
        params["params_*.json"] --> weights["Set Weights and Biases"]
        
        embedding --> model["FastText Model"]
        pool --> model
        fc --> model
        weights --> model
    end
```

Example from FastText embedding model:
```python
class NET(nn.Module):
    def __init__(self, seq_len):
        super().__init__()
        net = []
        net.append(nn.Embedding(25006, 100, padding_idx=1))
        set_weights(net[-1], '0037.sub_405A30.params_0.json')
        
        net.append(nn.AvgPool2d((seq_len, 1)))
        
        net.append(nn.Linear(in_features=100, out_features=1))
        set_weights(net[-1], '0031.sub_4046E0.params_0.json')
        set_biases(net[-1], '0019.sub_401D70.params_0.json')
        
        self.seq = nn.ModuleList(net)
```

Sources: [evaluation/fasttext_embedding_tvm_v07_O0/embedding_tvmO0_rebuild.py:30-72](), [evaluation/fasttext_embedding_tvm_v07_O3/embedding_tvmO3_rebuild.py:31-70]()

## Model Evaluation Process

After reconstruction, the models are evaluated to verify that they correctly replicate the behavior of the original compiled model. This is done by running both the original compiled model and the reconstructed PyTorch model on the same input data and comparing their outputs.

```mermaid
flowchart TB
    subgraph "Model Evaluation Pipeline"
        direction LR
        
        input["Input Data (e.g., cat.bin)"] --> original["Original DNN Executable"]
        input --> rebuilt["Rebuilt PyTorch Model"]
        
        original --> orig_output["Original Output"]
        rebuilt --> rebuilt_output["Rebuilt Output"]
        
        orig_output --> compare["Compare Results"]
        rebuilt_output --> compare
        
        compare --> result["Evaluation Result"]
    end
```

The evaluation process is automated by the `decompile_eval.sh` script, which runs the decompilation and rebuilding for multiple models and compares their outputs:

```bash
echo " - Rebuilt model output:"
cd $CUR_DIR/evaluation/resnet18_tvm_v07_O0/
python3 ./resnet18_tvm_O0_rebuild.py /home/cat.bin 2>&-
echo " - DNN Executable output:"
$DATA_DIR/TVM-v0.7/resnet18_tvm_O0/resnet18_tvm_O0_strip /home/cat.bin
```

Sources: [decompile_eval.sh:357-896]()

## Model-Specific Rebuilding

The rebuilding process adapts to different model architectures based on the decompiled metadata. Below is a comparison of different model rebuilding processes:

| Model Type | Special Handling | Example File |
|------------|------------------|--------------|
| ResNet     | Residual connections, BatchNorm layers | resnet18_tvm_O*_rebuild.py |
| VGG        | Feature extraction and classifier stages | vgg16_tvm_O*_rebuild.py |
| FastText   | Embedding and pooling operations | embedding_tvmO*_rebuild.py |

For models with batch normalization layers, additional parameters like mean, variance, gamma, and beta are loaded:

```python
def set_bn_weights(module: nn.modules, json_path: str):
    w = read_json(json_path)
    w = w.reshape(w.shape[1])
    module.weight = torch.nn.Parameter(w)
    module.training = False

def set_mean(module: nn.modules, json_path: str):
    w = read_json(json_path)
    w = w.reshape(w.shape[1])
    module.running_mean = w

def set_var(module: nn.modules, json_path: str):
    w = read_json(json_path)
    w = w.reshape(w.shape[1])
    module.running_var = w
```

Sources: [evaluation/resnet18_tvm_v07_O0/resnet18_tvm_O0_rebuild.py:32-52](), [evaluation/resnet18_tvm_v07_O3/resnet18_tvm_O3_rebuild.py:32-52]()

## Integration with Decompilation Pipeline

The model rebuilding component is the final stage of the BTD system, following the decompilation process that extracts the model structure and parameters.

```mermaid
flowchart LR
    subgraph "BTD Pipeline with Model Rebuilding"
        direction LR
        
        binary["DNN Executable"] --> dynamic["Dynamic Instrumentation"]
        dynamic --> trace["Trace Collection"]
        trace --> symbolic["Symbolic Execution"]
        symbolic --> shape["Shape Recovery"]
        shape --> param["Parameter Extraction"]
        
        param --> topo["Network Topology (topo_list.json)"]
        param --> meta["Layer Metadata (meta_data.json)"]
        param --> weights["Parameter Files (*.params_*.json)"]
        
        topo --> rebuild["Model Rebuilding"]
        meta --> rebuild
        weights --> rebuild
        
        rebuild --> model["Functional PyTorch Model"]
    end
```

The rebuilding component receives the outputs of the decompilation process and produces a functional PyTorch model that can be used for inference or further analysis.

Sources: [decompile_eval.sh:1-356]()

## Summary

The model rebuilding component of the BTD system takes the decompiled model specifications and reconstructs a functional PyTorch model that replicates the behavior of the original compiled DNN. This involves:

1. Loading the network topology and layer specifications
2. Creating PyTorch modules for each layer
3. Loading extracted parameters into the modules
4. Implementing the forward pass to handle the flow of data through the network

The system supports rebuilding various types of models, including convolutional networks (ResNet, VGG) and embedding models (FastText), and has been evaluated on models compiled with different frameworks (TVM, Glow) and optimization levels.

---

# Page: Usage Guide

# Usage Guide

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

</details>



This guide provides comprehensive instructions for using the Binary-to-DNN (BTD) system to decompile deep neural network executables and rebuild them as functional models. It covers the entire workflow from installation to evaluation. For information about the system architecture and technical details, see [System Architecture](#2) and [Technical Details](#4).

## Installation

Before using BTD, you need to set up the environment with all required dependencies.

### Prerequisites

BTD requires the following software:

| Component | Version | Notes |
|-----------|---------|-------|
| Operating System | Ubuntu 18.04 | |
| Git | Latest | For repository management |
| GCC/G++ | 7.5.0 | For compiling PIN tools |
| Make | 4.1 | For building components |
| Python3 | 3.6.9+ | Main language for decompilation scripts |
| Intel PIN | 3.14 | For dynamic binary instrumentation |
| IDA Pro | 7.5 (optional) | For disassembly (pre-processed results included) |

Python dependencies:
- numpy==1.19.5
- torch>=1.9.0
- torchvision>=0.11.2
- fastBPE==0.1.0
- tqdm==4.64.1

Sources: [README.md:19-35]()

### Installation Steps

1. **Clone the repository**:
   ```bash
   git clone https://github.com/monkbai/DNN-decompiler.git
   cd DNN-decompiler
   ```

2. **Download and set up Intel PIN 3.14**:
   - Download PIN from [Intel's website](https://www.intel.com/content/www/us/en/developer/articles/tool/pin-a-binary-instrumentation-tool-downloads.html)
   - Extract the PIN archive to a directory of your choice
   - Update the `pin_home` variable in [config.py]()

3. **Create required directories**:
   ```bash
   mkdir <path_to_pin_home>/source/tools/MyPinTool/obj-intel64
   ```

4. **Compile PIN tools**:
   ```bash
   python3 pin_tools.py
   ```

5. **Download the evaluation data**:
   - Download [BTD-data.zip](https://www.dropbox.com/s/ifzc4d7z4czbpvv/BTD-data.zip?dl=0)
   - Extract it to a directory of your choice
   - Update `DATA_DIR` in [decompile_eval.sh]()

6. **Operator inference data** (optional, for operator inference):
   - Download [data.zip](https://www.dropbox.com/s/prg0vmei2x781wy/data.zip?dl=0) and [output.zip](https://www.dropbox.com/s/e8rgxp2u3f01omn/output.zip?dl=0)
   - Extract them to `operator_inference/data` and `operator_inference/output` respectively

```mermaid
flowchart TD
    subgraph "BTD Installation Process"
        A["Clone Repository"] --> B["Download Intel PIN 3.14"]
        B --> C["Update pin_home in config.py"]
        C --> D["Create Required Directories"]
        D --> E["Compile PIN Tools with pin_tools.py"]
        E --> F["Download BTD-data.zip"]
        F --> G["Update DATA_DIR in decompile_eval.sh"]
        G --> H["Download Operator Inference Data (Optional)"]
        H --> I["Installation Complete"]
    end
```

Sources: [README.md:19-36](), [README.md:72-85](), [pin_tools.py]()

## Decompiling Models

The decompilation process involves recovering the full model specification from a compiled DNN executable.

### General Decompilation Workflow

```mermaid
flowchart LR
    subgraph "Decompilation Process"
        A["DNN Executable"] --> B["Trace Collection & Filtering"]
        B --> C["Operator Type Inference"]
        C --> D["Shape Recovery"]
        D --> E["Parameter Extraction"]
        E --> F["Generate JSON Outputs"]
    end

    F --> G["topo_list.json\nNetwork Topology"]
    F --> H["meta_data.json\nLayer Dimensions"]
    F --> I["params_*.json\nParameter Values"]
```

Sources: [README.md:114-120](), [decompile_eval.sh:13-353]()

### Decompiling a Specific Model

To decompile a model, you need:
1. The compiled executable
2. Disassembled functions (provided in the data package)
3. A sample input

The basic decompilation command follows this pattern:

```bash
cd evaluation/<model_directory>
python3 <model>_decompile.py <funcs_dir> <executable> <input_data> <log_path> <label_file>
```

For example, to decompile VGG16 compiled with TVM v0.7 O0:

```bash
cd evaluation/vgg16_tvm_v07_O0/
python3 ./vgg16_tvm_O0_decompile.py $TMP_DIR/vgg16_funcs $TMP_DIR/vgg16_tvm_O0_strip $TMP_DIR/cat.bin $TMP_DIR/func_call.log $TMP_DIR/label.txt
```

Sources: [decompile_eval.sh:153-156](), [evaluation/vgg16_tvm_v07_O0/vgg16_tvm_O0_decompile.py:16-29]()

### Decompilation Outputs

The decompilation process produces several JSON files:

1. **topo_list.json**: Describes the network topology, including how layers are connected
   ```json
   [
       1,                  // node id
       "0031.txt",         // func id (func name)
       "bias_add",         // operator type
       [                   // input addresses
           "0x50a5e0",     // output address of previous node
           "0x22e2b1e0"    // biases address
       ],
       "0x114b1e0",        // output address
       [
           0               // input node id
       ],
       0                   // occurrence index of the func
   ]
   ```

2. **meta_data.json**: Contains dimensions for each operator
   ```json
   [
       "0049.txt",     // func_id (or func name)
       [               // dimensions
           [           // filter/weights dimensions
               64.0,
               3.0,
               3,
               3
           ],
           [           // input dimensions
               1,
               3.0,
               226.0,
               226.0
           ],
           [           // output dimensions
               1,
               64.0,
               224,
               224
           ]
       ],
       "0x405040",     // operator entry
       "conv2d",       // operator type
       1,              // has parameters
       1,              // stride = 1
       1               // padding = 1
   ]
   ```

3. **Parameter files**: For example, `0031.weights_0.json` contains the parameter values for the first weight tensor in function 0031.

Sources: [README.md:113-141](), [evaluation/resnet18_tvm_v07_O0/resnet18_tvm_O0_decompile.py:181-228]()

## Rebuilding Models

After decompiling a model, you can rebuild it as a functional PyTorch model.

### Rebuilding Process

```mermaid
flowchart TD
    subgraph "Model Rebuilding"
        A["topo_list.json\n(Network Topology)"] --> D["Instantiate PyTorch Layers"]
        B["meta_data.json\n(Layer Dimensions)"] --> D
        D --> E["Connect Layers"]
        E --> F["Load Parameters"]
        C["Parameter Files"] --> F
        F --> G["Complete PyTorch Model"]
    end
```

Sources: [README.md:181-194](), [evaluation/vgg16_tvm_v07_O0/vgg16_tvm_O0_rebuild.py]()

### Rebuilding a Specific Model

To rebuild a model, use the corresponding rebuild script:

```bash
cd evaluation/<model_directory>
python3 <model>_rebuild.py <input_data>
```

For example, to rebuild VGG16:

```bash
cd evaluation/vgg16_tvm_v07_O0/
python3 ./vgg16_tvm_O0_rebuild.py /path/to/input.bin
```

The rebuild script:
1. Creates a PyTorch model with the appropriate architecture
2. Loads the weights and biases from the parameter files
3. Passes the input through the model to get predictions

Sources: [decompile_eval.sh:584-588](), [evaluation/vgg16_tvm_v07_O0/vgg16_tvm_O0_rebuild.py:139-171]()

### Example Rebuild Code Structure

For example, here's how a VGG16 model is rebuilt:

```python
class SE_VGG(nn.Module):
    def __init__(self, num_classes):
        super().__init__()
        # Define layers
        net = []
        
        # Block 1
        net.append(nn.Conv2d(in_channels=3, out_channels=64, kernel_size=3, padding=1, stride=1))
        set_weights(net[0], './0064.weights_0.json')
        set_biases(net[0], './0019.biases_0.json')
        net.append(nn.ReLU())
        # ... more layers ...
        
        # Add net into class property
        self.extract_feature = nn.Sequential(*net)
        
        # Define classifier
        classifier = []
        classifier.append(nn.Linear(in_features=512*7*7, out_features=4096))
        set_weights(classifier[-1], './0040.dense_weights_0.json')
        set_biases(classifier[-1], './0046.biases_0.json')
        # ... more layers ...
        
        self.classifier = nn.Sequential(*classifier)

    def forward(self, x):
        feature = self.extract_feature(x)
        feature = feature.view(x.size(0), -1)
        classify_result = self.classifier(feature)
        return classify_result
```

Sources: [evaluation/vgg16_tvm_v07_O0/vgg16_tvm_O0_rebuild.py:30-136]()

## Evaluation Pipeline

The evaluation pipeline compares the outputs of the rebuilt model and the original executable to verify correctness.

### Evaluation Workflow

```mermaid
flowchart TD
    subgraph "Evaluation Process"
        A["Input Data\n(e.g., cat.bin)"] --> B["Run Rebuilt Model"]
        A --> C["Run Original Executable"]
        B --> D["Rebuilt Model Output"]
        C --> E["Original Executable Output"]
        D --> F["Compare Outputs"]
        E --> F
        F --> G["Verify Correctness"]
    end
```

Sources: [README.md:184-194](), [decompile_eval.sh:357-353]()

### Running the Evaluation

The `decompile_eval.sh` script automates the entire decompilation and evaluation process for all supported models:

```bash
./decompile_eval.sh
```

This script:
1. Decompiles each model
2. Rebuilds each model
3. Runs both the rebuilt model and original executable with the same input
4. Compares the outputs

For a more targeted evaluation, you can modify the script or run individual sections.

Sources: [decompile_eval.sh:1-353]()

### Operator Inference Evaluation

To evaluate the operator inference component:

```bash
./op_infer_eval.sh
```

This evaluates how accurately the system identifies operator types from assembly code.

Sources: [README.md:86-101](), [operator_inference/AE/run_accuracy.py:4-9]()

### Results Summarization

To summarize and analyze the evaluation results:

```bash
./summarization.sh
```

This generates various accuracy metrics for:
- Operator inference accuracy
- Dimension inference accuracy
- Parameter extraction accuracy
- Recompilation correctness

Sources: [README.md:197-210]()

## Example Usage Workflow

Below is a complete example workflow for decompiling, rebuilding, and evaluating VGG16 compiled with TVM v0.7 O0:

1. **Decompile the model**:
   ```bash
   cd evaluation/vgg16_tvm_v07_O0/
   python3 ./vgg16_tvm_O0_decompile.py $DATA_DIR/TVM-v0.7/vgg16_tvm_O0/vgg16_funcs $DATA_DIR/TVM-v0.7/vgg16_tvm_O0/vgg16_tvm_O0_strip $DATA_DIR/TVM-v0.7/vgg16_tvm_O0/cat.bin $DATA_DIR/TVM-v0.7/vgg16_tvm_O0/func_call.log $DATA_DIR/TVM-v0.7/vgg16_tvm_O0/label.txt
   ```

2. **Rebuild the model**:
   ```bash
   python3 ./vgg16_tvm_O0_rebuild.py /home/cat.bin
   ```

3. **Evaluate by comparing outputs**:
   ```bash
   # This shows both outputs for comparison
   python3 ./vgg16_tvm_O0_rebuild.py /home/cat.bin
   $DATA_DIR/TVM-v0.7/vgg16_tvm_O0/vgg16_tvm_O0_strip /home/cat.bin
   ```

Example output:
```
 - Rebuilt model output:
Result: 282
Confidence: 9.341153
 - DNN Executable output:
The maximum position in output vector is: 282, with max-value 9.341150.
timing: 566.89 ms (create), 0.54 ms (set_input), 4034.66 ms (run), 0.00 ms (get_output), 0.61 ms (destroy)
```

The matching prediction (282) confirms that the decompilation and rebuilding were successful.

Sources: [README.md:184-194](), [decompile_eval.sh:153-156](), [decompile_eval.sh:584-588]()

## Supported Models and Compilers

BTD supports multiple DNN models and compilers:

| Models | Compilers |
|--------|-----------|
| ResNet18 | TVM v0.7 (O0, O3) |
| VGG16 | TVM v0.8 (O0, O3) |
| Inception V1 | TVM v0.9.dev (O0, O3) |
| ShuffleNet V2 | Glow 2020 |
| MobileNet | Glow 2021 |
| EfficientNet | Glow 2022 |
| FastText Embedding | |

Sources: [README.md:42-47]()

## Troubleshooting

### Common Issues

1. **Missing PIN tool directory**:
   - Ensure you've created the directory `<path_to_pin_home>/source/tools/MyPinTool/obj-intel64`
   - Run `python3 pin_tools.py` to compile the PIN tools

2. **Memory requirements**:
   - Symbolic execution can consume significant memory
   - Ensure your machine has at least 16GB RAM, preferably more

3. **Disk space requirements**:
   - Full evaluation requires about 120GB disk space
   - Individual model decompilation requires much less

4. **Precision differences**:
   - Small differences in output values (but same predicted class) are expected due to floating-point precision differences between PyTorch and compiled code

### Model-Specific Adjustments

Some models may require manual adjustments to ensure correct rebuilding:

1. **ResNet18 with TVM**:
   - Some shapes may need manual correction as shown in [evaluation/resnet18_tvm_v07_O0/resnet18_tvm_O0_decompile.py:219-225]()

2. **Missing or incorrect operator types**:
   - Check and update the operator type mapping in [operator_inference/AE/transform.json]()

Sources: [README.md:38-40](), [README.md:180-194](), [evaluation/resnet18_tvm_v07_O0/resnet18_tvm_O0_decompile.py:219-225]()

---

# Page: Installation

# Installation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [LICENSE](LICENSE)
- [README.md](README.md)
- [artifact-appendix-badges.pdf](artifact-appendix-badges.pdf)
- [operator_inference/AE/accuracy.py](operator_inference/AE/accuracy.py)
- [operator_inference/AE/run_accuracy.py](operator_inference/AE/run_accuracy.py)
- [operator_inference/AE/transform.json](operator_inference/AE/transform.json)
- [operator_inference/engine.py](operator_inference/engine.py)

</details>



This page details the process of installing the BTD (DNN Executables Decompiler) system. For information about using the system to decompile models, see [Decompiling Models](#3.2).

## System Prerequisites

BTD requires the following software components to operate properly:

```
Ubuntu 18.04
Git
GCC/G++ (7.5.0)
Make (4.1)
Python3 (3.6.9 or higher)
  - numpy-1.19.5
  - torch (1.9.0 or higher)
  - torchvision (0.11.2)
  - fastBPE (0.1.0)
  - tqdm (4.64.1)
Intel PIN (3.14)
IDA Pro (optional)
```

Sources: [README.md:20-33]()

### Hardware Recommendations

BTD was evaluated on a server equipped with:
- Intel Xeon CPU E5-2683
- 256GB RAM
- Nvidia GeForce RTX 2080 GPU

While the full trace collection for all DNN executables requires approximately 1TB of storage space, the evaluation with pre-filtered traces needs approximately 120GB of disk space. The symbolic execution engine may consume significant memory resources, so please ensure your system has sufficient RAM.

Sources: [README.md:39-40]()

## Installation Methods

BTD can be installed using two approaches:

1. Using the provided Docker image (recommended for easier setup)
2. Manual installation from the source repository

### Installation Workflow

```mermaid
flowchart TD
    subgraph "Docker Installation (Recommended)"
        direction TB
        A["Download Docker Image"] --> B["Import Docker Image"]
        B --> C["Create Container"]
        C --> D["Access Container Shell"]
    end
    
    subgraph "Manual Installation"
        direction TB
        E["Clone Repository"] --> F["Install Prerequisites"]
        F --> G["Configure Intel PIN"]
        G --> H["Compile PIN Tools"]
        H --> I["Download Datasets"]
    end
    
    D --> J["BTD System Ready"]
    I --> J
```

Sources: [README.md:52-86]()

## Method 1: Using Docker (Recommended)

The Docker image contains all necessary components and prerequisites pre-installed, making it the simplest way to get started with BTD.

1. **Download the Docker image**:
   ```bash
   wget https://www.dropbox.com/s/o43uoxrxisozdq5/BTD-artifact.tar?dl=0 -O BTD-artifact.tar
   ```

2. **Import the Docker image**:
   ```bash
   cat BTD-artifact.tar | docker import - btd-artifact
   ```

3. **Create a container**:
   ```bash
   docker run -dit --name BTD-AE btd-artifact /bin/bash
   ```

4. **Access the container's shell**:
   ```bash
   docker exec -it BTD-AE /bin/bash
   cd /home
   ```

The Docker container includes all the prerequisites, PIN tools, and necessary data, allowing you to immediately start using BTD.

Sources: [README.md:52-66]()

## Method 2: Manual Installation

### Step 1: Clone the Repository

```bash
git clone https://github.com/monkbai/DNN-decompiler.git
cd DNN-decompiler
git pull  # Ensure you have the latest version
```

### Step 2: Set Up Intel PIN

1. **Download Intel PIN 3.14** from [Intel's website](https://www.intel.com/content/www/us/en/developer/articles/tool/pin-a-binary-instrumentation-tool-downloads.html)

2. **Create required directories**:
   ```bash
   mkdir <path_to_pin_home>/source/tools/MyPinTool/obj-intel64
   ```

3. **Update PIN path in configuration**:
   - Edit `config.py` and update the `pin_home` variable to point to your PIN installation directory

4. **Compile PIN tools**:
   ```bash
   python3 pin_tools.py
   ```

This script will copy and compile all the PIN tools listed in the `MyPinTool/` directory.

Sources: [README.md:72-81](), [README.md:228-230]()

### Step 3: Download Required Data

1. **Download evaluation data**:
   ```bash
   wget https://www.dropbox.com/s/ifzc4d7z4czbpvv/BTD-data.zip?dl=0 -O BTD-data.zip
   unzip BTD-data.zip
   ```

2. **Update the data directory**:
   - Edit `decompile_eval.sh` and update the `DATA_DIR` variable to point to the extracted data directory

3. **Download operator inference data**:
   ```bash
   wget https://www.dropbox.com/s/prg0vmei2x781wy/data.zip?dl=0 -O data.zip
   wget https://www.dropbox.com/s/e8rgxp2u3f01omn/output.zip?dl=0 -O output.zip
   
   # Extract to appropriate directories
   mkdir -p operator_inference/data operator_inference/output
   unzip data.zip -d operator_inference/data
   unzip output.zip -d operator_inference/output
   ```

Sources: [README.md:83-86](), [README.md:246-248]()

## System Components After Installation

```mermaid
flowchart TD
    subgraph "BTD Core Components"
        pin_tools["pin_tools.py
        PIN Interface & Compilation"]
        
        trace_filter["trace_filter.py
        Dynamic Taint Analysis"]
        
        se_engine["se_engine.py
        Symbolic Execution Engine"]
        
        explain["explain.py
        Shape Recovery Heuristics"]
        
        mem_slices["mem_slices.py
        Memory Region Analysis"]
        
        utils["utils.py
        Core Orchestration"]
    end
    
    subgraph "Operator Inference"
        data_loader["data_loader.py
        Assembly Loading"]
        
        engine["engine.py
        Model Training & Inference"]
        
        models["models.py
        Attention Models"]
    end
    
    subgraph "Evaluation & Decompilation"
        decompile_eval["decompile_eval.sh
        Main Evaluation Script"]
        
        model_scripts["evaluation/*_decompile.py
        Model-specific Decompilation"]
    end
    
    utils --> pin_tools
    utils --> trace_filter
    utils --> se_engine
    utils --> explain
    explain --> mem_slices
    
    engine --> models
    data_loader --> engine
    
    decompile_eval --> model_scripts
    model_scripts --> utils
    model_scripts --> se_engine
    model_scripts --> explain
```

Sources: [README.md:213-236]()

## Verifying Installation

To verify that BTD is correctly installed, you can run the operator inference evaluation script:

```bash
cd DNN-decompiler
./op_infer_eval.sh
```

The output should contain operator inference results in the following format:

```
COMPILER_OPTION-MODEL-OPERATOR_NAME Pred: PREDICTED_TYPE
COMPILER_OPTION-MODEL-OPERATOR_NAME Label: ACTUAL_TYPE
```

For example:
```
GLOW_2021-vgg16-libjit_fc_f Pred: matmul
GLOW_2021-vgg16-libjit_fc_f Label: matmul
```

You can also run the full decompilation evaluation to test all components:

```bash
./decompile_eval.sh
```

This script will decompile and rebuild all 63 DNN executables. It takes approximately 24 hours to complete and will store outputs in the `evaluation/` directory.

Sources: [README.md:91-96](), [README.md:106-109]()

## Notes About IDA Pro

BTD relies on IDA Pro (version 7.5) for disassembly, which is commercial software not included in the repository. For evaluation purposes, the repository provides the disassembly results directly as input for BTD.

The scripts used for disassembly with IDA are located in the `ida/` directory. While IDA Pro is the recommended tool, any full-fledged disassembly tool can be used as a replacement.

Sources: [README.md:36-37]()

## Available Datasets

All datasets used in BTD are available for download:

| Dataset | Description | Download Link |
|---------|-------------|---------------|
| Docker Image | Complete environment for artifact evaluation | https://www.dropbox.com/s/o43uoxrxisozdq5/BTD-artifact.tar?dl=0 |
| Evaluation Data | Filtered traces, disassembled functions, and DNN executables | https://www.dropbox.com/s/ifzc4d7z4czbpvv/BTD-data.zip?dl=0 |
| Operator Inference Data | Data for training and evaluating operator inference | https://www.dropbox.com/s/prg0vmei2x781wy/data.zip?dl=0 (data.zip)<br>https://www.dropbox.com/s/e8rgxp2u3f01omn/output.zip?dl=0 (output.zip) |
| ONNX Models | Original DNN models | https://www.dropbox.com/s/x8gwqyej7fla3rz/DNN_models.zip?dl=0 |
| Compiled DNN Executables | Executables compiled from the ONNX models | https://www.dropbox.com/s/lf297rjgx7e39id/DNN_executables.zip?dl=0 |
| Model Inputs | Input data for testing models | https://www.dropbox.com/s/nook5hs9srjveev/images.zip?dl=0<br>https://www.dropbox.com/s/9y0k71dbowixs8w/embedding_input.zip?dl=0 |

Sources: [README.md:240-262]()

---

# Page: Decompiling Models

# Decompiling Models

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [decompile_eval.sh](decompile_eval.sh)
- [evaluation/fasttext_embedding_tvm_v07_O0/embedding_tvmO0_decompile.py](evaluation/fasttext_embedding_tvm_v07_O0/embedding_tvmO0_decompile.py)
- [evaluation/fasttext_embedding_tvm_v07_O0/embedding_tvmO0_rebuild.py](evaluation/fasttext_embedding_tvm_v07_O0/embedding_tvmO0_rebuild.py)
- [evaluation/fasttext_embedding_tvm_v07_O3/embedding_tvmO3_decompile.py](evaluation/fasttext_embedding_tvm_v07_O3/embedding_tvmO3_decompile.py)
- [evaluation/fasttext_embedding_tvm_v07_O3/embedding_tvmO3_rebuild.py](evaluation/fasttext_embedding_tvm_v07_O3/embedding_tvmO3_rebuild.py)
- [evaluation/resnet18_tvm_v07_O0/resnet18_tvm_O0_decompile.py](evaluation/resnet18_tvm_v07_O0/resnet18_tvm_O0_decompile.py)
- [evaluation/resnet18_tvm_v07_O0/resnet18_tvm_O0_rebuild.py](evaluation/resnet18_tvm_v07_O0/resnet18_tvm_O0_rebuild.py)
- [evaluation/resnet18_tvm_v07_O3/resnet18_tvm_O3_decompile.py](evaluation/resnet18_tvm_v07_O3/resnet18_tvm_O3_decompile.py)
- [evaluation/resnet18_tvm_v07_O3/resnet18_tvm_O3_rebuild.py](evaluation/resnet18_tvm_v07_O3/resnet18_tvm_O3_rebuild.py)
- [evaluation/shufflenet_tvm_v07_O0/shufflenet_tvm_O0_decompile.py](evaluation/shufflenet_tvm_v07_O0/shufflenet_tvm_O0_decompile.py)
- [evaluation/vgg16_tvm_v07_O0/vgg16_tvm_O0_decompile.py](evaluation/vgg16_tvm_v07_O0/vgg16_tvm_O0_decompile.py)
- [evaluation/vgg16_tvm_v07_O0/vgg16_tvm_O0_rebuild.py](evaluation/vgg16_tvm_v07_O0/vgg16_tvm_O0_rebuild.py)
- [evaluation/vgg16_tvm_v07_O3/vgg16_tvm_O3_decompile.py](evaluation/vgg16_tvm_v07_O3/vgg16_tvm_O3_decompile.py)
- [evaluation/vgg16_tvm_v07_O3/vgg16_tvm_O3_rebuild.py](evaluation/vgg16_tvm_v07_O3/vgg16_tvm_O3_rebuild.py)

</details>



This page provides detailed instructions for decompiling deep neural network (DNN) executables into high-level specifications using the BTD (Binary To DNN) decompiler. The focus is on extracting the full model information from compiled binaries, including operator types, network topology, shapes, and parameters. For information about rebuilding decompiled models back into executable PyTorch models, see [Rebuilding Models](#3.3).

## Decompilation Pipeline Overview

The decompilation process involves several key stages that work together to recover the complete model specification from a compiled binary.

```mermaid
flowchart TD
    binary["DNN Executable Binary"]
    binary --> func_trace["Function Trace Collection"]
    func_trace --> shape_recovery["Shape Recovery"]
    shape_recovery --> param_extract["Parameter Extraction"]
    param_extract --> output["Decompiled Model"]
    
    subgraph "Function Trace Collection"
        direction TB
        func_inst["Dynamic Instrumentation"] --> func_log["Function Call Logging"]
        func_log --> layer_seq["Layer Sequence Identification"]
        layer_seq --> comp_graph["Computational Graph Construction"]
    end
    
    subgraph "Shape Recovery"
        direction TB
        trace_gen["Trace Generation"] --> trace_filter["Trace Filtering"]
        trace_filter --> symb_exec["Symbolic Execution"]
        symb_exec --> shape_infer["Shape Inference"]
    end
    
    subgraph "Parameter Extraction"
        direction TB
        mem_dump["Memory Dumping"] --> param_reorg["Parameter Reorganization"]
        param_reorg --> param_store["Parameter Storage"]
    end
```

Sources: [decompile_eval.sh:9-46](). [evaluation/resnet18_tvm_v07_O0/resnet18_tvm_O0_decompile.py:37-47](), [evaluation/resnet18_tvm_v07_O3/resnet18_tvm_O3_decompile.py:40-46]()

## Supported Models and Compilers

BTD supports decompilation of various neural network architectures compiled with different DNN compilers at various optimization levels.

### Supported Model Architectures

| Model Architecture | Description |
|-------------------|-------------|
| ResNet18 | Residual network with 18 layers |
| VGG16 | Very deep convolutional network with 16 layers |
| MobileNet | Lightweight model for mobile devices |
| EfficientNet | Scalable model balancing accuracy and efficiency |
| ShuffleNet | Lightweight model with channel shuffle operations |
| Inception | Network with inception modules |
| FastText | Text embedding model |

### Supported Compilers and Optimization Levels

| Compiler | Versions | Optimization Levels |
|----------|----------|---------------------|
| TVM | v0.7, v0.8, v0.9.dev | O0 (unoptimized), O3 (optimized) |
| Glow | 2020, 2021, 2022 | Default |

Sources: [decompile_eval.sh:9-353]()

## Decompilation Process

The decompilation process consists of three main steps: function trace collection, shape recovery, and parameter extraction.

### Step 1: Function Trace Collection

This step involves instrumenting the binary to collect function call traces and reconstruct the computational graph of the model.

```mermaid
flowchart LR
    binary["DNN Executable"]
    input["Input Data (e.g., cat.bin)"]
    label["Label File"]
    
    binary --> pin["Intel PIN Tools"]
    input --> pin
    pin --> trace["Function Call Trace"]
    label --> layer_id["Layer Identification"]
    trace --> layer_id
    layer_id --> topo["Topological List"]
    layer_id --> meta["Meta Data"]
    
    subgraph "Function Call Analysis"
        topo -->|"topo_list.json"| cg["Computational Graph"]
        meta -->|"meta_data.json"| cg
    end
```

To collect function traces:

1. Prepare the executable binary and input data file
2. Execute the binary with PIN instrumentation to collect function calls
3. Process the function call log to identify layers
4. Generate the topological list and metadata for the computational graph

Example command:

```bash
# Basic function trace collection
utils.get_funcs_trace(prog_path, in_data, log_path, label_file, compiler='tvm')
utils.print_layer_label_tvm(log_path)

# Function trace collection for fused operators
utils.get_funcs_trace(prog_path, in_data, log_path, label_file, compiler='tvm', only_fused=True)
utils.print_layer_label_tvm(log_path, config_path='config.json', only_fused=True)

# Extract computational graph
func_meta_data, topo_list = utils.print_input_id(log_path)
```

Sources: [evaluation/resnet18_tvm_v07_O0/resnet18_tvm_O0_decompile.py:37-47](), [evaluation/resnet18_tvm_v07_O3/resnet18_tvm_O3_decompile.py:40-46](), [evaluation/vgg16_tvm_v07_O0/vgg16_tvm_O0_decompile.py:39-43]()

### Step 2: Shape Recovery

This step recovers the shapes of inputs, outputs, weights, and biases for each layer in the network.

```mermaid
flowchart TD
    subgraph "Shape Recovery Process"
        direction TB
        func_files["ASM Function Files"]
        inst_trace["Generate Instruction Trace"]
        symbolic["Symbolic Execution"]
        shape_analysis["Shape Analysis"]
        
        func_files --> filter["Trace Filter"]
        filter --> inst_trace
        inst_trace --> symbolic
        symbolic --> shape_analysis
        shape_analysis --> results["Shape Results"]
    end
    
    conv_dense["Handle Conv2D/Dense Layers"]
    other["Handle Other Layers\n(Pool, Add, etc.)"]
    
    results --> conv_dense
    results --> other
    
    conv_dense --> shapes["Layer Shapes"]
    other --> shapes
    
    shapes --> store["Store in meta_data.json"]
```

The shape recovery process:

1. Filter assembly files to identify function types (Conv2D, Dense, etc.)
2. For each function:
   - Generate instruction trace
   - Apply symbolic execution to analyze memory operations
   - Recover shape information based on analysis
3. Store shape information in the metadata

For convolutional layers, the shape includes:
- Filter dimensions (output channels, input channels, kernel height, kernel width)
- Input dimensions (batch, channels, height, width)
- Output dimensions (batch, channels, height, width)
- Additional layout information for optimized binaries

Example command for shape recovery:

```bash
# Prepare symbolic execution engine with external functions
se_engine.extern_functions = {'0x400c10': 'memset'}

# Handle convolutional and dense layers
func_shape = utils.handle_all_conv(prog_path, in_data, label_file, 
                                  func_trace_map, compiler='tvm', 
                                  topo_list=topo_list)

# Handle other layer types
for asm_file in asm_files:
    if 'pool' in func_type or 'add' in func_type or other_supported_types:
        utils.generate_inst_trace(asm_file, tmp_log_path, prog_path, in_data)
        utils.generate_symbolic_expression(asm_file, tmp_log_path, exp_log_path)
        shape = utils.recover_shape_tvm(asm_file, exp_log_path, 
                                       mem_read_log_path, mem_write_log_path,
                                       prog_path, in_data, func_type=func_type)
```

Sources: [evaluation/resnet18_tvm_v07_O0/resnet18_tvm_O0_decompile.py:62-149](), [evaluation/resnet18_tvm_v07_O3/resnet18_tvm_O3_decompile.py:54-149](), [evaluation/vgg16_tvm_v07_O0/vgg16_tvm_O0_decompile.py:52-142]()

### Step 3: Parameter Extraction

The final step extracts the actual parameter values (weights, biases) from the binary.

```mermaid
flowchart LR
    subgraph "Parameter Extraction"
        meta["Meta Data with Shapes"]
        dump["Memory Dump at Address"]
        reshape["Reshape According to Shape Info"]
        save["Save as JSON Files"]
        
        meta --> |"For each parameter"| dump
        dump --> reshape
        reshape --> save
    end
    
    save --> weights["Weights JSON"]
    save --> biases["Biases JSON"]
    save --> norm["BatchNorm Params JSON"]
```

Parameter extraction process:

1. Process metadata to identify parameters to extract
2. For each parameter:
   - Determine shape and memory location
   - Dump memory from the binary at execution time
   - Reshape the data according to the recovered shape
   - Save as JSON file
3. Special handling for different layer types:
   - Conv2D: Extract weights and biases
   - Dense: Extract weights and biases
   - BatchNorm: Extract mean, variance, gamma, beta parameters

Example command for parameter extraction:

```bash
# Extract parameters for each function in meta_data
for meta_data in func_meta_data:
    func_name = meta_data[0]
    w_shape = list(meta_data[1])
    dump_point = meta_data[2]
    func_type = meta_data[3]
    data_index = meta_data[6]
    
    # For convolutional layers, extract the filter shape
    if func_type == 'conv2d':
        w_shape = w_shape[0]
    
    # Extract parameters
    utils.extract_params_tvm(prog_path, in_data, w_shape, dump_point, 
                           mem_dump_log_path, func_name, 
                           func_type, data_index)
```

The output of this step is a collection of JSON files containing the model parameters:
- `{func_name}.weights_{idx}.json` - Weight parameters
- `{func_name}.biases_{idx}.json` - Bias parameters
- `{func_name}.gamma_{idx}.json`, `{func_name}.beta_{idx}.json`, etc. - Normalization parameters

Sources: [evaluation/resnet18_tvm_v07_O0/resnet18_tvm_O0_decompile.py:186-286](), [evaluation/vgg16_tvm_v07_O0/vgg16_tvm_O0_decompile.py:186-254](), [evaluation/fasttext_embedding_tvm_v07_O0/embedding_tvmO0_decompile.py:86-102]()

## Running the Decompilation for Different Models

The BTD system includes scripts for decompiling various models compiled with different frameworks and optimization levels. These scripts implement the decompilation process described above for specific models.

### Example: Decompiling a TVM-compiled ResNet18

```bash
# Change to the model directory
cd evaluation/resnet18_tvm_v07_O0/

# Run the decompilation script
python3 ./resnet18_tvm_O0_decompile.py [funcs_dir] [prog_path] [in_data] [log_path] [label_file]
```

Where:
- `funcs_dir`: Directory containing disassembled functions
- `prog_path`: Path to the compiled model executable
- `in_data`: Path to input data file (e.g., cat.bin)
- `log_path`: Path to save function call logs
- `label_file`: Path to label file

### Using the Evaluation Script

For batch decompilation of multiple models, you can use the `decompile_eval.sh` script:

```bash
# Run the evaluation script
./decompile_eval.sh
```

This script automatically decompiles all supported models for each compiler and optimization level, generating the necessary metadata and parameter files for subsequent model rebuilding.

Sources: [decompile_eval.sh:13-353]()

## Output Files

The decompilation process produces several key output files:

| File | Description |
|------|-------------|
| `topo_list.json` | Topological list representing the model's computational graph |
| `meta_data.json` | Metadata for each layer including shapes and types |
| `new_meta_data.json` | Updated metadata with padding, stride, and parameter indices |
| `{func_name}.weights_{idx}.json` | Weight parameters for convolutional/dense layers |
| `{func_name}.biases_{idx}.json` | Bias parameters |
| `{func_name}.gamma_{idx}.json` | BatchNorm gamma parameters |
| `{func_name}.beta_{idx}.json` | BatchNorm beta parameters |
| `{func_name}.mean_{idx}.json` | BatchNorm mean parameters |
| `{func_name}.var_{idx}.json` | BatchNorm variance parameters |

These files contain all the information needed to rebuild the model as described in the [Rebuilding Models](#3.3) section.

Sources: [evaluation/resnet18_tvm_v07_O0/resnet18_tvm_O0_decompile.py:191-192](), [evaluation/resnet18_tvm_v07_O3/resnet18_tvm_O3_decompile.py:194-195]()

## Decompilation for Special Model Types

Some model architectures require special handling during decompilation.

### FastText Embedding Models

FastText embedding models use a different architecture than standard convolutional networks:

```mermaid
flowchart LR
    input["Input Tokens"] --> embed["Embedding Layer"]
    embed --> pool["Average Pooling"]
    pool --> linear["Linear Layer"]
    linear --> output["Output Score"]
```

To decompile FastText models:

1. Recover the computational graph
2. Identify embedding, pooling, and linear layers
3. Determine embedding dictionary size and embedding dimension
4. Extract parameters for each component

Example command:

```bash
# Function type-specific shape recovery for embedding models
func_data = {
    'embedding': '0037.sub_405A30.txt',
    'avg_pool': '0025.sub_403330.txt',
    'matmul': '0031.sub_4046E0.txt',
    'add': '0019.sub_401D70.txt'
}

for func_type, func_name in func_data.items():
    utils.generate_inst_trace(func_name, tmp_log_path, prog_path, in_data)
    utils.generate_symbolic_expression(func_name, tmp_log_path, exp_log_path)
    shape = utils.recover_shape_tvm(func_name, exp_log_path,
                                   mem_read_log_path, mem_write_log_path,
                                   prog_path, in_data, func_type=func_type)
```

Sources: [evaluation/fasttext_embedding_tvm_v07_O0/embedding_tvmO0_decompile.py:34-81](), [evaluation/fasttext_embedding_tvm_v07_O3/embedding_tvmO3_decompile.py:34-81]()

## Troubleshooting Common Issues

When decompiling models, you might encounter several common issues:

1. **Incorrect shape inference**: This can happen for models with unusual architectures or compiler optimizations. You may need to manually fix the shapes:

   ```python
   # Example of manual shape correction
   if meta_data[0] == '0153.txt':
       new_shape = list(meta_data[1])
       new_shape[0] = [128, 64, 3, 3]  # Corrected shape
       meta_data[1] = tuple(new_shape)
       meta_data[4] = 1  # padding
       meta_data[5] = 2  # stride
   ```

2. **Missing or incorrect layer types**: For some optimized models, layer types might not be correctly identified. Check the layer identification in the log files and adjust if necessary.

3. **Memory access errors**: If parameter extraction fails, it might be due to incorrect memory address calculations. Verify the memory dump addresses and check if external functions are correctly identified:

   ```python
   # Correctly identify external functions for memory operations
   se_engine.extern_functions = {'0x400c10': 'memset'}
   ```

Sources: [evaluation/resnet18_tvm_v07_O0/resnet18_tvm_O0_decompile.py:217-226](), [evaluation/resnet18_tvm_v07_O3/resnet18_tvm_O3_decompile.py:247-253]()

## Decompilation Results Verification

To verify the correctness of the decompilation, you can compare the output of the original binary with the output of the rebuilt model on the same input.

The `decompile_eval.sh` script includes verification steps that run both the original binary and the rebuilt model on the same input file (typically a cat image) and compare their outputs:

```bash
# Example verification from decompile_eval.sh
echo " - efficientnet_tvm_v07_O0"
echo " - Rebuilt model output:"
cd $CUR_DIR/evaluation/efficient_tvm_v07_O0/
python3 ./efficientnet_tvm_O0_rebuild.py /home/cat.bin
echo " - DNN Executable output:"
$DATA_DIR/TVM-v0.7/efficientnet_tvm_O0/efficientnet_lite4_tvm_O0_strip /home/cat_transpose.bin
```

A successful decompilation should result in nearly identical outputs from both the original binary and the rebuilt PyTorch model.

Sources: [decompile_eval.sh:357-896]()

---

# Page: Rebuilding Models

# Rebuilding Models

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [evaluation/fasttext_embedding_tvm_v07_O3/embedding_tvmO3_decompile.py](evaluation/fasttext_embedding_tvm_v07_O3/embedding_tvmO3_decompile.py)
- [evaluation/fasttext_embedding_tvm_v07_O3/embedding_tvmO3_rebuild.py](evaluation/fasttext_embedding_tvm_v07_O3/embedding_tvmO3_rebuild.py)
- [evaluation/resnet18_tvm_v07_O3/resnet18_tvm_O3_decompile.py](evaluation/resnet18_tvm_v07_O3/resnet18_tvm_O3_decompile.py)
- [evaluation/resnet18_tvm_v07_O3/resnet18_tvm_O3_rebuild.py](evaluation/resnet18_tvm_v07_O3/resnet18_tvm_O3_rebuild.py)
- [evaluation/vgg16_tvm_v07_O3/vgg16_tvm_O3_decompile.py](evaluation/vgg16_tvm_v07_O3/vgg16_tvm_O3_decompile.py)
- [evaluation/vgg16_tvm_v07_O3/vgg16_tvm_O3_rebuild.py](evaluation/vgg16_tvm_v07_O3/vgg16_tvm_O3_rebuild.py)
- [validation/build_input.py](validation/build_input.py)
- [validation/rand_choose.py](validation/rand_choose.py)

</details>



This document provides a detailed technical reference on how decompiled neural network models are reconstructed into functional PyTorch implementations. This is the final stage in the BTD decompilation pipeline, taking the outputs from the decompilation process (network topology, layer specifications, and extracted parameters) and producing an executable neural network model.

For information about the decompilation process that extracts these specifications, see [Core Decompilation Pipeline](#2.1).

## Model Rebuilding Overview

The model rebuilding process assembles information gathered during decompilation into a fully functional PyTorch model. This involves constructing the network architecture, loading the extracted parameters, and implementing the computational flow according to the recovered network topology.

```mermaid
flowchart TD
    subgraph "Model Rebuilding Process"
        direction LR
        
        topoJSON["topo_list.json
        Network Topology"] --> modelBuilder["PyTorch Model Builder"]
        
        metaJSON["meta_data.json
        Layer Specifications"] --> modelBuilder
        
        paramsJSON["Parameter JSON Files
        Weights & Biases"] --> paramLoader["Parameter Loader"]
        
        paramLoader --> modelBuilder
        
        modelBuilder --> pyModel["Rebuilt PyTorch Model"]
        
        pyModel --> inference["Model Inference"]
        
        inference --> results["Prediction Results"]
    end
```

Sources: [evaluation/resnet18_tvm_v07_O3/resnet18_tvm_O3_decompile.py:194-195](), [evaluation/resnet18_tvm_v07_O3/resnet18_tvm_O3_rebuild.py:9-16]()

## Components of Model Rebuilding

### 1. Input Artifacts

The rebuilding process uses three main types of input artifacts:

1. **Network Topology (topo_list.json)** - Describes the connections between layers
2. **Layer Metadata (meta_data.json)** - Contains specifications for each layer, including dimensions and operations
3. **Parameter Files (*.json)** - Contains the weights and biases for each layer

```mermaid
classDiagram
    class "topo_list.json" {
        Array of Layer Connections
        [source_layer, layer_name, op_type, inputs[]]
    }
    
    class "meta_data.json" {
        Array of Layer Details
        [func_name, dimensions, address, op_type, ...]
    }
    
    class "Parameter Files" {
        Weights File: layer_name.weights_N.json
        Biases File: layer_name.biases_N.json
    }
    
    "topo_list.json" --> "Rebuilt Model": "Defines computational graph"
    "meta_data.json" --> "Rebuilt Model": "Specifies layer attributes"
    "Parameter Files" --> "Rebuilt Model": "Provides trained parameters"
```

Sources: [evaluation/resnet18_tvm_v07_O3/resnet18_tvm_O3_decompile.py:194-195](), [evaluation/vgg16_tvm_v07_O3/vgg16_tvm_O3_decompile.py:198-199]()

### 2. Parameter Loading Mechanism

The rebuilding process includes utility functions for loading and setting parameters to PyTorch modules:

| Function | Purpose | Source File |
|----------|---------|-------------|
| `read_json` | Loads parameters from JSON file into PyTorch tensor | All rebuild files |
| `set_weights` | Sets weights for network layers | All rebuild files |
| `set_biases` | Sets bias parameters for layers | All rebuild files |

Sources: [evaluation/resnet18_tvm_v07_O3/resnet18_tvm_O3_rebuild.py:10-29](), [evaluation/vgg16_tvm_v07_O3/vgg16_tvm_O3_rebuild.py:8-27]()

## Rebuilding Process by Model Type

The rebuilding implementation varies slightly depending on the type of neural network being reconstructed. Below we detail the process for different network architectures.

### Convolutional Neural Networks (CNNs)

For CNN models like ResNet and VGG, the rebuilding process follows these steps:

1. Create a PyTorch model class that inherits from `nn.Module`
2. Construct layers according to the recovered topology
3. Load weights and biases for each layer
4. Implement the forward method with proper connections

```mermaid
flowchart LR
    subgraph "CNN Model Rebuilding"
        direction TB
        
        defineClass["Define Model Class
        Inherits nn.Module"] --> createLayers["Create Layer Containers"]
        
        createLayers --> constructConvs["Construct Conv Layers
        with Recovered Dimensions"]
        
        createLayers --> constructFC["Construct FC Layers"]
        
        constructConvs --> loadParams["Load Parameters
        from JSON Files"]
        
        constructFC --> loadParams
        
        loadParams --> implementForward["Implement Forward Method
        with Correct Connections"]
    end
```

Sources: [evaluation/resnet18_tvm_v07_O3/resnet18_tvm_O3_rebuild.py:55-212](), [evaluation/vgg16_tvm_v07_O3/vgg16_tvm_O3_rebuild.py:30-136]()

#### ResNet Implementation

For ResNet models, the rebuilding process must handle residual connections and the specific structure of basic blocks.

Key aspects of ResNet rebuilding:
- Creation of each convolutional layer with proper dimensions
- Implementation of residual connections through direct addition operations
- Handling of special cases like the first large kernel convolutional layer
- Implementation of the final global pooling and fully connected layer

The forward method is implemented by tracking layer dependencies and adding residual connections where needed.

Sources: [evaluation/resnet18_tvm_v07_O3/resnet18_tvm_O3_rebuild.py:193-215]()

#### VGG Implementation 

VGG models follow a simpler sequential structure with blocks of convolution, ReLU, and pooling layers.

Key aspects of VGG rebuilding:
- Sequential blocks of convolutional layers followed by ReLU and pooling
- Final fully connected layers for classification
- Simpler forward implementation due to the sequential nature

Sources: [evaluation/vgg16_tvm_v07_O3/vgg16_tvm_O3_rebuild.py:30-136]()

### Natural Language Processing (NLP) Models

For NLP models like FastText embedding models, the rebuilding process handles embedding layers and pooling operations:

```mermaid
flowchart TD
    subgraph "Embedding Model Structure"
        direction TB
        
        input["Input Tensor
        Tokenized Text"] --> embed["Embedding Layer
        Set with Extracted Weights"]
        
        embed --> reshape["Reshape to
        [batch, 1, seq_len, emb_dim]"]
        
        reshape --> pool["Average Pooling
        Over Sequence Length"]
        
        pool --> squeeze["Squeeze
        Remove Singleton Dimensions"]
        
        squeeze --> linear["Linear Layer
        Classification/Regression"]
    end
```

Key aspects of NLP model rebuilding:
- Proper handling of embedding layers
- Average pooling over token embeddings
- Linear layers for classification or regression

Sources: [evaluation/fasttext_embedding_tvm_v07_O3/embedding_tvmO3_rebuild.py:31-70]()

## Running and Validating Rebuilt Models

Once rebuilt, models can be executed for inference and validated against the original model's outputs:

```mermaid
flowchart LR
    subgraph "Model Execution Flow"
        direction TB
        
        inputPrep["Prepare Input
        Load & Transform Data"] --> modelLoad["Instantiate Rebuilt Model
        Initialize with Parameters"]
        
        modelLoad --> inference["Run Inference
        Forward Pass"]
        
        inference --> postProcess["Post-process Results
        Find Max Index/Value"]
        
        postProcess --> evaluate["Evaluate Output
        Compare with Original"]
    end
```

The rebuilt models include code for:
1. Loading input data (e.g., images)
2. Preprocessing the input to match the expected format
3. Running inference through the model
4. Extracting and interpreting the results

Sources: [evaluation/resnet18_tvm_v07_O3/resnet18_tvm_O3_rebuild.py:218-268](), [evaluation/vgg16_tvm_v07_O3/vgg16_tvm_O3_rebuild.py:139-188](), [evaluation/fasttext_embedding_tvm_v07_O3/embedding_tvmO3_rebuild.py:73-108]()

## Input Data Preparation

The rebuilt models require properly formatted input data. This often involves:

1. Reading raw input (e.g., images, text)
2. Preprocessing (resizing, normalization, tokenization)
3. Converting to the appropriate tensor format

For image models, preprocessing typically includes:
- Resizing to the expected dimensions (e.g., 224×224)
- Normalizing pixel values
- Transposing to channel-first format (for PyTorch)

Sources: [validation/build_input.py:8-95](), [evaluation/resnet18_tvm_v07_O3/resnet18_tvm_O3_rebuild.py:224-231]()

For NLP models, preprocessing typically includes:
- Tokenization
- Converting to tensor format with proper shape

Sources: [evaluation/fasttext_embedding_tvm_v07_O3/embedding_tvmO3_rebuild.py:74-77](), [validation/build_input.py:108-119]()

## ONNX Export Support

The rebuilt models also include functionality to export to ONNX format for interoperability with other frameworks and deployment platforms:

```python
torch.onnx.export(model,               # The rebuilt PyTorch model
                  input_tensor,        # Example input tensor
                  "<model_name>_rebuild.onnx",  # Output file
                  export_params=True,  # Include parameters
                  opset_version=10,    # ONNX version
                  input_names=['input'],
                  output_names=['output'])
```

This allows the rebuilt models to be used with various inference engines and deployment tools beyond PyTorch.

Sources: [evaluation/resnet18_tvm_v07_O3/resnet18_tvm_O3_rebuild.py:258-266](), [evaluation/vgg16_tvm_v07_O3/vgg16_tvm_O3_rebuild.py:179-187](), [evaluation/fasttext_embedding_tvm_v07_O3/embedding_tvmO3_rebuild.py:98-107]()

---

# Page: Evaluation Pipeline

# Evaluation Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cat_transpose.bin](cat_transpose.bin)
- [decompile_eval.sh](decompile_eval.sh)
- [evaluation/fasttext_embedding_tvm_v07_O0/embedding_tvmO0_decompile.py](evaluation/fasttext_embedding_tvm_v07_O0/embedding_tvmO0_decompile.py)
- [evaluation/fasttext_embedding_tvm_v07_O0/embedding_tvmO0_rebuild.py](evaluation/fasttext_embedding_tvm_v07_O0/embedding_tvmO0_rebuild.py)
- [evaluation/resnet18_tvm_v07_O0/resnet18_tvm_O0_decompile.py](evaluation/resnet18_tvm_v07_O0/resnet18_tvm_O0_decompile.py)
- [evaluation/resnet18_tvm_v07_O0/resnet18_tvm_O0_rebuild.py](evaluation/resnet18_tvm_v07_O0/resnet18_tvm_O0_rebuild.py)
- [evaluation/shufflenet_tvm_v07_O0/shufflenet_tvm_O0_decompile.py](evaluation/shufflenet_tvm_v07_O0/shufflenet_tvm_O0_decompile.py)
- [evaluation/vgg16_tvm_v07_O0/vgg16_tvm_O0_decompile.py](evaluation/vgg16_tvm_v07_O0/vgg16_tvm_O0_decompile.py)
- [evaluation/vgg16_tvm_v07_O0/vgg16_tvm_O0_rebuild.py](evaluation/vgg16_tvm_v07_O0/vgg16_tvm_O0_rebuild.py)
- [op_infer_eval.sh](op_infer_eval.sh)
- [parameter_accuracy.py](parameter_accuracy.py)
- [recompile_correctness.py](recompile_correctness.py)
- [summarization.sh](summarization.sh)

</details>



The Evaluation Pipeline provides a comprehensive framework for testing and validating the Binary-To-DNN (BTD) decompiler system across multiple compiler frameworks, model architectures, and optimization levels. This page documents the components, workflow, and usage of the evaluation pipeline that verifies the system's ability to accurately recover neural network specifications from compiled binaries.

## Overview

The BTD evaluation pipeline tests the system's performance across the following dimensions:

- **Neural Network Architectures**: ResNet18, VGG16, MobileNet, EfficientNet, Inception, ShuffleNet, and FastText embedding
- **Compiler Frameworks**: TVM and Glow
- **Compiler Versions**: TVM v0.7, v0.8, v0.9.dev; Glow 2020, 2021, 2022
- **Optimization Levels**: O0 (unoptimized) and O3 (highly optimized)

This creates a comprehensive test matrix with 63 distinct model configurations.

```mermaid
flowchart TD
    subgraph "Evaluation Pipeline"
        direction TB
        
        op_inference["Operator Inference Evaluation"]
        decompile["Model Decompilation & Rebuilding"]
        param_accuracy["Parameter Extraction Accuracy"]
        functional["Functional Correctness Testing"]
        
        op_inference --> decompile
        decompile --> param_accuracy
        decompile --> functional
        
        summarization["Results Analysis & Summarization"]
        
        param_accuracy --> summarization
        functional --> summarization
    end
```

Sources: [op_infer_eval.sh](), [decompile_eval.sh](), [parameter_accuracy.py](), [recompile_correctness.py](), [summarization.sh]()

## Evaluation Components

### Operator Inference Evaluation

The operator inference evaluation assesses the system's ability to correctly identify operator types (convolution, pooling, etc.) from the assembly code of compiled functions.

```mermaid
flowchart LR
    subgraph "Operator Inference Evaluation"
        direction TB
        
        compiled_funcs["Compiled Function Assembly"] --> pretrained_model["Pre-trained Inference Model"]
        pretrained_model --> predictions["Operator Type Predictions"]
        predictions --> accuracy["Accuracy Calculation"]
        
        subgraph "Configuration Variants"
            direction TB
            tvm_config["TVM Variants:\nv0.7_O0, v0.7_O3\nv0.8_O0, v0.8_O3\nv0.9_O0, v0.9_O3"]
            glow_config["Glow Variants:\n2020, 2021, 2022"]
        end
        
        config["Compiler Configuration"] --> pretrained_model
        tvm_config --> config
        glow_config --> config
    end
```

The operator inference evaluation is executed using `op_infer_eval.sh`, which runs the inference model on the extracted function assembly code for each compiler configuration. The script loads pre-trained models for each compiler configuration and evaluates their accuracy on the test set.

Sources: [op_infer_eval.sh:1-28]()

### Model Decompilation and Rebuilding

The decompilation evaluation tests the system's ability to recover the complete DNN specification from compiled binaries and rebuild functionally equivalent PyTorch models.

```mermaid
flowchart TD
    subgraph "Decompilation & Rebuilding Process"
        direction TB
        
        binary["DNN Executable"] --> trace["Execution Trace Collection"]
        trace --> filter["Trace Filtering"]
        filter --> symbolic["Symbolic Execution"]
        symbolic --> shape["Layer Shape Recovery"]
        shape --> param["Parameter Extraction"]
        
        param --> rebuild["Model Rebuilding"]
        shape --> rebuild
        
        rebuild --> model["Rebuilt PyTorch Model"]
        
        binary --> original_exec["Original Executable Inference"]
        model --> rebuilt_exec["Rebuilt Model Inference"]
        
        original_exec --> compare["Output Comparison"]
        rebuilt_exec --> compare
        
        compare --> results["Accuracy Results"]
    end
```

The decompilation script (`decompile_eval.sh`) automates this process for each model and compiler configuration, executing the following steps:

1. **Trace collection and filtering**: Executes the DNN binary and collects execution traces
2. **Symbolic execution**: Analyzes the execution traces to recover layer operations
3. **Shape recovery**: Infers the dimensions of each layer
4. **Parameter extraction**: Extracts weights and biases from the binary
5. **Model rebuilding**: Constructs a PyTorch model with the recovered specification
6. **Correctness validation**: Compares the outputs of the original executable and the rebuilt model

Sources: [decompile_eval.sh:1-897](), [evaluation/resnet18_tvm_v07_O0/resnet18_tvm_O0_decompile.py:1-287](), [evaluation/vgg16_tvm_v07_O0/vgg16_tvm_O0_decompile.py:1-250](), [evaluation/fasttext_embedding_tvm_v07_O0/embedding_tvmO0_decompile.py:1-103](), [evaluation/shufflenet_tvm_v07_O0/shufflenet_tvm_O0_decompile.py:1-201]()

### Parameter Extraction Accuracy

The parameter accuracy evaluation measures how accurately the system recovers the model weights and biases from the compiled binary.

```mermaid
flowchart LR
    subgraph "Parameter Accuracy Evaluation"
        direction TB
        
        json_files["Parameter JSON Files"] --> param_count["Parameter Count Calculation"]
        param_count --> total_params["Total Parameter Count"]
        param_count --> dimension_count["Dimension Count"]
        
        error_params["Error Parameter Count"] --> accuracy_calc["Accuracy Calculation"]
        total_params --> accuracy_calc
        dimension_count --> accuracy_calc
        
        accuracy_calc --> results["Parameter Accuracy %"]
    end
```

The parameter accuracy is measured using `parameter_accuracy.py`, which:

1. Counts the total number of parameters and dimensions in the model
2. Calculates the error in parameter extraction
3. Reports the percentage accuracy for both parameter values and dimensions

Sources: [parameter_accuracy.py:1-79]()

### Functional Correctness Testing

The functional correctness evaluation tests whether the rebuilt models produce the same outputs as the original compiled binaries when given the same input.

```mermaid
flowchart TB
    subgraph "Functional Correctness Testing"
        direction TB
        
        cat_image["Input Image (cat.bin)"] --> original["Original DNN Executable"]
        cat_image --> rebuilt["Rebuilt PyTorch Model"]
        
        original --> original_output["Original Output\n(Class ID/Confidence)"]
        rebuilt --> rebuilt_output["Rebuilt Output\n(Class ID/Confidence)"]
        
        original_output --> compare["Compare Outputs"]
        rebuilt_output --> compare
        
        compare --> |"Match"| pass["Pass"]
        compare --> |"Mismatch"| fail["Fail"]
        
        pass --> stats["Success Rate Calculation"]
        fail --> stats
    end
```

The functional correctness test is performed by `recompile_correctness.py`, which:

1. Runs the rebuilt model on the test input (usually a cat image)
2. Runs the original executable on the same input
3. Compares the outputs (usually the top predicted class)
4. Reports whether the outputs match ("Pass") or don't match ("Fail")
5. Calculates the overall success rate

Sources: [recompile_correctness.py:1-443](), [evaluation/vgg16_tvm_v07_O0/vgg16_tvm_O0_rebuild.py:1-188](), [evaluation/resnet18_tvm_v07_O0/resnet18_tvm_O0_rebuild.py:1-334](), [evaluation/fasttext_embedding_tvm_v07_O0/embedding_tvmO0_rebuild.py:1-113]()

## Evaluation Workflow

The complete evaluation workflow is orchestrated through a set of shell scripts that execute each component in sequence.

```mermaid
flowchart LR
    subgraph "Evaluation Workflow Execution"
        direction TB
        
        op_infer["op_infer_eval.sh"] --> decompile["decompile_eval.sh"]
        decompile --> summarize["summarization.sh"]
        
        summarize --> tables["Generate Result Tables"]
        
        tables --> table2["Table 2: Topology Recovery"]
        tables --> table3["Table 3: Operator Accuracy"]
        tables --> table4["Table 4: Parameter Accuracy"]
        tables --> table5["Table 5: Functional Correctness"]
    end
```

### Step 1: Operator Inference Evaluation

Run the operator inference evaluation using the pre-trained models:

```bash
./op_infer_eval.sh
```

This script evaluates the operator inference model on all compiler configurations, producing accuracy metrics for each configuration.

Sources: [op_infer_eval.sh:1-28]()

### Step 2: Model Decompilation and Rebuilding

The decompilation and rebuilding process is the most time-intensive part of the evaluation, taking approximately 22 hours to complete for all models:

```bash
./decompile_eval.sh
```

This script processes all 63 model configurations, performing:
1. Decompilation (trace collection, symbolic execution, shape recovery)
2. Parameter extraction
3. Model rebuilding
4. Output comparison

The script is organized by compiler framework, version, and optimization level, with each section handling a specific configuration.

Sources: [decompile_eval.sh:1-897]()

### Step 3: Results Analysis and Summarization

After completing the evaluation, the results are analyzed and summarized:

```bash
./summarization.sh
```

This script generates four summary tables:
1. **Table 2**: Network topology recovery results
2. **Table 3**: Operator type inference accuracy
3. **Table 4**: Parameter extraction accuracy
4. **Table 5**: Functional correctness results

Sources: [summarization.sh:1-25]()

## Evaluation Test Matrix

The evaluation covers a comprehensive matrix of models and compiler configurations:

| Model Architecture | TVM v0.7 |  TVM v0.8  | TVM v0.9.dev | Glow 2020 | Glow 2021 | Glow 2022 |
|-------------------|----------|------------|--------------|-----------|-----------|-----------|
| ResNet18          | O0, O3   | O0, O3     | O0, O3       | ✓         | ✓         | ✓         |
| VGG16             | O0, O3   | O0, O3     | O0, O3       | ✓         | ✓         | ✓         |
| MobileNet         | O0, O3   | O0, O3     | O0, O3       | ✓         | ✓         | ✓         |
| EfficientNet      | O0, O3   | O0, O3     | O0, O3       | ✓         | ✓         | ✓         |
| Inception         | O0, O3   | O0, O3     | O0, O3       | ✓         | ✓         | ✓         |
| ShuffleNet        | O0, O3   | O0, O3     | O0, O3       | ✓         | ✓         | ✓         |
| FastText          | O0, O3   | O0, O3     | O0, O3       | ✓         | ✓         | ✓         |

Sources: [decompile_eval.sh:1-897]()

## Key Files in the Evaluation Pipeline

The evaluation pipeline consists of several key files that work together:

1. **Evaluation Control Scripts**:
   - `op_infer_eval.sh`: Controls the operator inference evaluation
   - `decompile_eval.sh`: Orchestrates the decompilation and rebuilding process
   - `summarization.sh`: Generates summary statistics and tables

2. **Evaluation Analysis Scripts**:
   - `parameter_accuracy.py`: Calculates parameter extraction accuracy
   - `recompile_correctness.py`: Tests functional correctness of rebuilt models

3. **Model-Specific Decompilation Scripts**:
   - `evaluation/<model>_<compiler>_<version>/`
   - Example: `evaluation/resnet18_tvm_v07_O0/resnet18_tvm_O0_decompile.py`
   - Example: `evaluation/vgg16_tvm_v07_O0/vgg16_tvm_O0_decompile.py`

4. **Model-Specific Rebuilding Scripts**:
   - Example: `evaluation/resnet18_tvm_v07_O0/resnet18_tvm_O0_rebuild.py`
   - Example: `evaluation/vgg16_tvm_v07_O0/vgg16_tvm_O0_rebuild.py`

Sources: [op_infer_eval.sh](), [decompile_eval.sh](), [summarization.sh](), [parameter_accuracy.py](), [recompile_correctness.py](), [evaluation/resnet18_tvm_v07_O0/resnet18_tvm_O0_decompile.py](), [evaluation/resnet18_tvm_v07_O0/resnet18_tvm_O0_rebuild.py](), [evaluation/vgg16_tvm_v07_O0/vgg16_tvm_O0_decompile.py](), [evaluation/vgg16_tvm_v07_O0/vgg16_tvm_O0_rebuild.py](), [evaluation/fasttext_embedding_tvm_v07_O0/embedding_tvmO0_decompile.py](), [evaluation/fasttext_embedding_tvm_v07_O0/embedding_tvmO0_rebuild.py]()

## Evaluation Results and Metrics

The evaluation pipeline produces several metrics to assess the system's performance:

1. **Operator Inference Accuracy**: Percentage of correctly identified operator types
2. **Topology Recovery Accuracy**: Correctness of the recovered network graph structure
3. **Parameter Extraction Accuracy**: Accuracy of recovered weights and biases
   - Dimension accuracy: Correctly recovered tensor dimensions
   - Parameter value accuracy: Correctness of parameter values
4. **Functional Correctness**: Whether the rebuilt model produces the same output as the original

The results are summarized in the tables generated by the `summarization.sh` script, providing a comprehensive view of the system's performance across all tested configurations.

Sources: [summarization.sh:1-25](), [parameter_accuracy.py:1-79](), [recompile_correctness.py:1-443]()

## Running the Evaluation Pipeline

To run the complete evaluation pipeline, execute the following commands in sequence:

```bash
# Step 1: Evaluate operator inference
./op_infer_eval.sh

# Step 2: Decompile and rebuild models (takes ~22 hours)
./decompile_eval.sh

# Step 3: Generate summary statistics and tables
./summarization.sh
```

Note that the full evaluation requires significant computational resources and time due to the large number of model configurations being tested.

Sources: [op_infer_eval.sh](), [decompile_eval.sh](), [summarization.sh]()

---

# Page: Technical Details

# Technical Details

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [config.py](config.py)
- [explain.py](explain.py)
- [mem_slices.py](mem_slices.py)
- [pin_tools.py](pin_tools.py)
- [se_engine.py](se_engine.py)
- [trace_filter.py](trace_filter.py)
- [utils.py](utils.py)

</details>



This document provides a comprehensive technical overview of the internal mechanisms and algorithms that power the BTD (DNN Executable Decompiler) system. It focuses on the core technical components that enable the extraction of neural network specifications from compiled binaries, including the dynamic instrumentation system, trace filtering, symbolic execution engine, and shape recovery techniques.

For information about system architecture at a higher level, see [System Architecture](#2). For usage instructions, see [Usage Guide](#3).

## Decompilation Pipeline Architecture

The decompilation process follows a multi-stage pipeline designed to progressively extract and reconstruct information from DNN executables. The pipeline consists of several interconnected components that handle different aspects of the decompilation process.

```mermaid
flowchart TD
    subgraph "DNN Decompilation Pipeline"
        direction TB
        
        input["DNN Executable"] --> trace["Dynamic Instrumentation"]
        trace --> filter["Trace Filtering"]
        filter --> symex["Symbolic Execution"]
        symex --> shape["Shape Recovery"]
        shape --> param["Parameter Extraction"]
        
        symex -.-> out1["Symbolic Expressions"]
        filter -.-> out2["Filtered Traces"]
        trace -.-> out3["Memory Access Patterns"]
        shape -.-> out4["Layer Dimensions"]
        param -.-> out5["Weight Parameters"]
        
        out1 --> rebuild["Model Rebuilding"]
        out2 --> rebuild
        out3 --> rebuild
        out4 --> rebuild
        out5 --> rebuild
        
        rebuild --> output["Reconstructed PyTorch Model"]
    end
```

Sources: [utils.py:10-20](), [utils.py:65-132](). [pin_tools.py:119-307](), [trace_filter.py:147-154](), [se_engine.py:169-399]()

## Dynamic Instrumentation System

BTD uses Intel PIN for dynamic binary instrumentation to monitor and capture runtime information from the executing DNN binary. This system enables precise tracking of memory accesses, instruction execution, and function calls.

```mermaid
flowchart LR
    subgraph "Dynamic Instrumentation System"
        direction TB
        
        binary["DNN Binary"] --> pintool["Intel PIN Tools"]
        
        subgraph "PIN Tools"
            direction TB
            
            inst["InstTrace.so
            Instruction tracing"]
            
            memRead["MemoryRead.so
            Memory read tracking"]
            
            memWrite["MemoryWrite.so
            Memory write tracking"]
            
            funcCall["FunCallTrace.so
            Function call tracking"]
            
            fusedFuncCall["FusedRdi.so
            TVM fused function tracking"]
            
            glowFuncCall["FunCallRdiRsi.so
            Glow function tracking"]
            
            memDump["MemoryDump_*.so
            Memory content extraction"]
        end
        
        pintool --> logs["Execution Logs"]
        logs --> trace["Trace Analysis"]
    end
```

The dynamic instrumentation system implements multiple specialized PIN tools:

1. **Instruction Tracing**: Captures detailed instruction execution logs with operands and memory accesses
2. **Memory Access Tracking**: Records memory read and write operations during layer execution
3. **Function Call Tracing**: Monitors function calls with compiler-specific parameter handling
4. **Memory Dumping**: Extracts parameter values from memory at specific execution points

These tools are invoked from Python through well-defined interfaces that handle communication with the PIN framework.

Sources: [pin_tools.py:46-80](), [pin_tools.py:119-307](), [utils.py:66-132]()

### Execution Trace Collection

The system collects execution traces by targeting specific functions identified in the DNN executable using their memory addresses. Based on the compiler (TVM, Glow), different tracing strategies are employed:

- For **TVM**, the system tracks parameter passing through registers with special handling for fused operations
- For **Glow**, the system captures register values (RDI, RSI) that hold input/output pointers

When working with large models, the system employs early stopping techniques to optimize trace collection by capturing only the first iterations of computation loops.

Sources: [pin_tools.py:223-306](), [trace_filter.py:16-46](), [utils.py:69-83]()

## Trace Filtering and Analysis

Execution traces from neural network operations can be extremely large. The trace filtering component implements a reverse taint analysis technique that greatly reduces trace size by focusing only on instructions relevant to the computation flow.

```mermaid
flowchart TD
    subgraph "Reverse Taint Analysis"
        direction TB
        
        fullTrace["Full Execution Trace"] --> reverse["Reverse Trace Order"]
        reverse --> seed["Select Target Memory Address"]
        seed --> taint["Mark Address as Tainted"]
        
        subgraph "Analysis Loop"
            direction LR
            inst["Get Next Instruction"] --> check{"Affects Tainted\nState?"}
            check -- "Yes" --> update["Update Taint State\nKeep Instruction"]
            check -- "No" --> discard["Discard Instruction"]
            update --> inst
            discard --> inst
        end
        
        taint --> Analysis Loop
        Analysis Loop --> filtered["Filtered Trace"]
    end
```

The reverse taint analysis works by:

1. Starting from a randomly selected memory address in the output region
2. Processing the execution trace in reverse order
3. Tracking which registers and memory locations are "tainted" (influence the output)
4. Keeping only instructions that either read from or write to tainted locations
5. Propagating taint through data dependencies

This approach dramatically reduces trace size while preserving all instructions essential to understanding the computation.

Sources: [trace_filter.py:153-327](), [trace_filter.py:425-547](), [trace_filter.py:693-731]()

### Memory Region Analysis

The system uses sophisticated memory region analysis to identify input, output, and weight memory areas by clustering related memory accesses. This is implemented in the `memory_slices` function, which:

1. Processes memory access logs to identify adjacent or overlapping regions
2. Combines contiguous memory regions into cohesive units
3. Distinguishes between different types of memory regions (input features, weights, output features)
4. Filters memory regions to separate inputs from outputs

Sources: [mem_slices.py:9-105](), [mem_slices.py:108-136](), [utils.py:595-598]()

## Symbolic Execution Engine

The symbolic execution engine tracks how data flows through the execution trace, generating symbolic expressions that represent the computation being performed. This lightweight symbolic execution focuses specifically on capturing the mathematical operations relevant to neural network computations.

```mermaid
flowchart LR
    subgraph "Symbolic Execution Engine"
        direction TB
        
        trace["Filtered Execution Trace"] --> parser["Instruction Parser"]
        
        subgraph "State Tracking"
            memState["Memory State
            Map<Address, Expression>"]
            
            regState["Register State
            Map<Register, Expression>"]
            
            xmmState["XMM Register State
            Map<XMMReg, Expression>"]
        end
        
        parser --> |"Update"| State Tracking
        
        subgraph "Instruction Handlers"
            direction LR
            
            mov["Movement Handlers
            mov, lea, etc."]
            
            arith["Arithmetic Handlers
            add, mul, div, etc."]
            
            simd["SIMD Handlers
            vmulss, vaddps, etc."]
            
            func["Function Handlers
            memset, expf, etc."]
        end
        
        parser --> Instruction Handlers
        Instruction Handlers --> |"Modify"| State Tracking
        
        State Tracking --> expressions["Symbolic Expressions"]
    end
```

The symbolic execution engine implements:

1. **Instruction Modeling**: Handlers for various x86-64 instructions relevant to DNN computations
2. **Memory and Register State**: Tracks symbolic values in memory locations and registers
3. **SIMD Operations**: Special handling for vector instructions used in optimized DNN kernels
4. **External Function Modeling**: Models specific library functions like `memset` and `expf`

The engine processes instructions sequentially, updating its internal state to reflect the effects of each instruction on memory and registers. The final output is a set of symbolic expressions that represent the mathematical operations performed by the DNN.

Sources: [se_engine.py:169-399](), [se_engine.py:626-805](), [se_engine.py:84-154]()

### Expression Generation

For each memory write in the filtered trace, the engine generates a symbolic expression that captures the computation leading to that value. These expressions follow patterns characteristic of different neural network operations:

- **Convolution**: Matrix multiplication patterns with offset access patterns
- **Matrix Multiplication**: Nested loop patterns with accumulation
- **Pooling**: Min/max operations over specific memory regions
- **Activation Functions**: Element-wise operations with specific patterns

The system focuses on extracting these patterns rather than performing full symbolic execution, which would be computationally impractical for complex DNN operations.

Sources: [se_engine.py:406-563](), [explain.py:86-236]()

## Shape Recovery Techniques

One of the most challenging aspects of DNN decompilation is recovering the precise shapes and dimensions of network layers. BTD implements specialized heuristics for different layer types to infer these dimensions from memory access patterns and symbolic expressions.

```mermaid
flowchart TD
    subgraph "Shape Recovery System"
        direction TB
        
        symExpr["Symbolic Expressions"] --> |"Parse"| patterns["Memory Access Patterns"]
        memRegions["Memory Regions"] --> |"Analyze"| memLayout["Memory Layout"]
        
        patterns --> layerType{"Layer Type\nDetection"}
        
        layerType -- "Convolution" --> convHeuristics["Conv2D Heuristics
        Filter shape, stride, padding"]
        
        layerType -- "Dense" --> denseHeuristics["Dense Heuristics
        Input/output dimensions"]
        
        layerType -- "Pooling" --> poolHeuristics["Pooling Heuristics
        Kernel size, stride"]
        
        layerType -- "Other" --> otherHeuristics["Other Layer Heuristics"]
        
        convHeuristics --> dimensions["Layer Dimensions"]
        denseHeuristics --> dimensions
        poolHeuristics --> dimensions
        otherHeuristics --> dimensions
        
        dimensions --> validation["Validate Dimensions"]
        validation --> refinement["Refinement Loop"]
        refinement --> dimensions
    end
```

### Convolution Layer Shape Recovery

For convolution layers, the system:

1. Analyzes memory access patterns in the symbolic expressions
2. Identifies distinctive offset patterns that correspond to filter applications
3. Infers input and output feature map dimensions
4. Guesses stride and padding values and validates them
5. Extracts filter shapes using memory region sizes and access patterns

Sources: [explain.py:308-502](), [utils.py:740-757]()

### Dense Layer Shape Recovery

For dense (fully-connected) layers, the system:

1. Analyzes memory access patterns for matrix multiplication operations
2. Calculates input and output dimensions based on memory region sizes
3. Verifies with actual memory access patterns in the trace

Sources: [explain.py:1629-1708](), [utils.py:758-761]()

### Pooling Layer Shape Recovery

For pooling layers, the system:

1. Identifies max/min operations in symbolic expressions
2. Analyzes the stride between successive operations
3. Infers kernel size from memory access patterns
4. Determines input and output dimensions

Sources: [explain.py:1870-1996](), [utils.py:769-772]()

## Parameter Extraction

After identifying layer types and their dimensions, BTD extracts the actual weight parameters from the executable's memory regions. This is accomplished through targeted memory dumping at specific execution points.

```mermaid
flowchart TD
    subgraph "Parameter Extraction System"
        direction TB
        
        topo["Network Topology"] --> paramLoc["Parameter Location Identification"]
        
        paramLoc --> |"Find Memory Regions"| memRegions["Weight Memory Regions"]
        memRegions --> |"Dump Memory"| dump["Memory Dump Tool"]
        
        dump --> raw["Raw Parameter Data"]
        raw --> |"Parse"| reshape["Reshape According to Layer Dimensions"]
        reshape --> |"Convert"| format["Format Parameters to Float32"]
        
        format --> finalParams["Extracted Parameters"]
        
        finalParams --> saveJSON["Save as JSON Files"]
    end
```

The parameter extraction system:

1. Uses the filtered traces to identify where weight parameters are accessed
2. Locates the memory regions containing these parameters
3. Dumps the raw memory content from these regions
4. Reshapes the parameters according to the recovered layer dimensions
5. Converts the binary data to floating-point values

For each layer, the extracted parameters are saved in JSON format for use in model rebuilding.

Sources: [pin_tools.py:309-403](), [utils.py:2086-2259]()

## Model Rebuilding Process

Once all the information has been extracted, BTD rebuilds a functional PyTorch model that replicates the behavior of the original compiled model.

```mermaid
flowchart LR
    subgraph "Model Rebuilding System"
        direction TB
        
        inputs["Inputs:
        - Topology (topo_list.json)
        - Layer Shapes (meta_data.json)
        - Parameters (param files)"] --> builder["Model Builder"]
        
        builder --> |"Create Model Structure"| structure["PyTorch Model Structure"]
        structure --> |"Load Parameters"| params["Layer Parameters"]
        params --> |"Set Layer Connections"| connections["Layer Connections"]
        
        connections --> finalModel["Reconstructed Model"]
        finalModel --> |"Verify"| verification["Model Verification"]
    end
```

The model rebuilding system:

1. Parses the extracted network topology to determine layer ordering and connections
2. Creates PyTorch layer objects with the recovered dimensions
3. Loads the extracted parameters into these layers
4. Establishes connections between layers based on the topology
5. Outputs a functional PyTorch model that replicates the original

This rebuilding process creates a model that is functionally equivalent to the original compiled model, allowing for further analysis, modification, or redeployment.

Sources: [utils.py:1883-2085](), [utils.py:2347-2420]()

## Compiler-Specific Handling

BTD implements specialized handling for different deep learning compilers, accounting for their unique compilation patterns and optimizations.

### TVM Compiler Support

For TVM-compiled models, BTD handles:

- Fused operations (multiple layers combined into a single function)
- Specific memory layouts used by TVM optimizations
- Entry function patterns for computational kernels
- TVM's parameter packing strategies

Sources: [utils.py:118-129](), [utils.py:136-221](), [utils.py:713-790]()

### Glow Compiler Support

For Glow-compiled models, BTD accounts for:

- Different parameter passing conventions
- Glow's memory management approach
- Special handling for operation types like insert_tensor
- Configuration-based layer identification

Sources: [utils.py:110-117](), [utils.py:374-481](), [utils.py:562-678]()

## Key Data Structures

The decompilation process is coordinated through several key data structures that track information across the pipeline stages:

| Data Structure | Purpose | Key Components |
|----------------|---------|----------------|
| `addr2label` | Maps function addresses to operator types | Address → Operator type label |
| `addr2funcs` | Maps function addresses to function names | Address → Function name |
| `addr2param` | Maps function IDs to parameter information | Node ID → [Address, Function name, (Inputs, Output)] |
| `func2param` | Maps function types to parameter layouts | Function type → Parameter labels |
| `topo_list` | Stores the network topology | List of [ID, Func name, Label, Inputs, Output, Input IDs, Count] |
| `mem_state` | Tracks symbolic memory state | Memory address → Symbolic expression |
| `tainted_regs` | Tracks tainted registers | Set of register names |
| `tainted_mems` | Tracks tainted memory addresses | Set of memory addresses |

These data structures facilitate information flow between different components of the system and maintain the state necessary for successful decompilation.

Sources: [utils.py:53-63](), [trace_filter.py:157-184](), [se_engine.py:104-122]()

## Error Handling and Robustness

BTD implements several strategies to ensure robustness against variations in compilation patterns:

1. **Multiple shape recovery attempts**: Tries different stride and padding values for convolutions
2. **Fallback mechanisms**: Uses alternative methods when primary shape recovery fails
3. **Heuristic refinement**: Iteratively improves shape estimates based on validation
4. **Compiler detection**: Adapts strategies based on detected compiler

These mechanisms allow BTD to handle a wide range of DNN models compiled with different settings and optimizations.

Sources: [utils.py:700-708](), [explain.py:600-638]()

---

# Page: Trace Collection and Filtering

# Trace Collection and Filtering

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [MyPinTool/FunCallTrace.cpp](MyPinTool/FunCallTrace.cpp)
- [MyPinTool/FusedRdi.cpp](MyPinTool/FusedRdi.cpp)
- [MyPinTool/InstTrace.cpp](MyPinTool/InstTrace.cpp)
- [MyPinTool/LocateData.cpp](MyPinTool/LocateData.cpp)
- [MyPinTool/MemoryDump.cpp](MyPinTool/MemoryDump.cpp)
- [MyPinTool/MemoryDump_2.cpp](MyPinTool/MemoryDump_2.cpp)
- [MyPinTool/MemoryDump_3.cpp](MyPinTool/MemoryDump_3.cpp)
- [MyPinTool/MemoryRead.cpp](MyPinTool/MemoryRead.cpp)
- [MyPinTool/MemoryWrite.cpp](MyPinTool/MemoryWrite.cpp)
- [MyPinTool/makefile](MyPinTool/makefile)
- [MyPinTool/makefile.rules](MyPinTool/makefile.rules)
- [config.py](config.py)
- [explain.py](explain.py)
- [mem_slices.py](mem_slices.py)
- [pin_tools.py](pin_tools.py)
- [se_engine.py](se_engine.py)
- [trace_filter.py](trace_filter.py)
- [utils.py](utils.py)

</details>



This page documents the trace collection and filtering system within BTD (DNN Executables Decompiler), which is responsible for gathering execution traces from compiled neural network binaries and analyzing them to extract critical information about the model's structure and behavior. This is a crucial first step in the decompilation pipeline that enables subsequent shape recovery and parameter extraction.

For information about symbolic execution, see [Symbolic Execution Engine](#4.2). For shape recovery process, see [Shape Recovery Heuristics](#4.3).

## Overview

The trace collection and filtering system uses dynamic instrumentation to capture execution information from DNN executables at runtime. It then applies reverse taint analysis to filter the collected traces, focusing on the essential operations that contribute to each layer's functionality in the neural network.

```mermaid
flowchart TD
    subgraph "Trace Collection and Filtering Process"
        direction TB
        
        dnn["DNN Executable"]
        
        subgraph "Trace Collection"
            direction LR
            pin["Intel PIN Tools"] --> |"Instrument"| collect_func["Function Call Tracing"]
            pin --> |"Instrument"| collect_mem["Memory Access Tracing"]
            collect_func --> func_trace["Function Call Traces"]
            collect_mem --> mem_trace["Memory R/W Traces"]
        end
        
        subgraph "Trace Filtering"
            direction LR
            reverse["Reverse Trace"]
            taint["Reverse Taint Analysis"]
            filter["Filtering by Relevance"]
        end
        
        subgraph "Memory Analysis"
            direction LR
            slice["Memory Slicing"]
            region["Memory Region Identification"]
            cluster["Region Clustering"]
        end
        
        dnn --> "Trace Collection"
        func_trace --> reverse
        mem_trace --> reverse
        reverse --> taint
        taint --> filter
        filter --> slice
        slice --> region
        region --> cluster
        
        cluster --> output["Filtered Traces & Memory Regions"]
    end
```

Sources:
- [utils.py:65-134](utils.py:65-134)
- [trace_filter.py:10-145](trace_filter.py:10-145)
- [mem_slices.py:9-106](mem_slices.py:9-106)

## Instrumentation Tools and Libraries

BTD uses Intel PIN for dynamic binary instrumentation, with custom PIN tools implemented in C++ and Python interfaces to control them.

```mermaid
classDiagram
    class "pin_tools" {
        +func_call_trace()
        +inst_trace_log()
        +mem_read_log() 
        +mem_write_log()
        +dump_dwords()
        +compile_all_tools()
    }
    
    class "PIN Tools" {
        +InstTrace.so
        +MemoryRead.so
        +MemoryWrite.so
        +FunCallTrace.so
        +MemoryDump.so
    }
    
    class "utils" {
        +get_funcs_trace()
        +print_layer_label_tvm()
        +print_input_id()
        +log_trace()
    }
    
    class "trace_filter" {
        +before_taint()
        +reverse_taint()
        +handle_inst()
    }
    
    "utils" --> "pin_tools" : Uses
    "pin_tools" --> "PIN Tools" : Interfaces with
    "trace_filter" --> "utils" : Uses
```

Sources:
- [pin_tools.py:45-100](pin_tools.py:45-100)
- [utils.py:10-20](utils.py:10-20)

### Pin Tool Configuration

The system uses a variety of specialized PIN tools for different types of instrumentation. The primary configuration is done in `config.py`, which sets up the PIN home directory and tool paths.

```
PIN_HOME
├── pin (executable)
└── source/tools/MyPinTool/
    ├── InstTrace.so         # Instruction tracing
    ├── MemoryRead.so        # Memory read logging
    ├── MemoryWrite.so       # Memory write logging
    ├── FunCallTrace.so      # Function call tracing
    ├── FusedRdi.so          # TVM function tracing
    ├── FunCallRdiRsi.so     # Glow function tracing
    └── MemoryDump.so        # Memory content dumping
```

Sources:
- [config.py:1-12](config.py:1-12)
- [pin_tools.py:47-99](pin_tools.py:47-99)

## Trace Collection

The trace collection process begins by identifying neural network operator functions within the executable and then instrumenting the binary to collect execution traces.

### Function Call Tracing

Function call tracing is the first step in the decompilation process. Different compilers (TVM, Glow) have different function calling conventions, so specific PIN tools are used for each.

```python
# For TVM
func_call_trace(prog_path, in_data, addr_list, log_path)  # Regular functions
fused_rdi(prog_path, in_data, addr_list, log_path)        # Fused operators

# For Glow
fun_call_rdi_rsi(prog_path, in_data, addr_list, log_path)  # Standard operators
```

The collected function call traces include:
- Function entry points
- Function parameters (pointers to input/output tensors)
- Return values

Sources:
- [utils.py:110-134](utils.py:110-134)
- [pin_tools.py:177-220](pin_tools.py:177-220)

### Instruction Tracing

For functions of interest, the system collects detailed instruction traces to understand their behavior. This is done using the `InstTrace.so` PIN tool.

```python
# Generate instruction trace for a function
generate_inst_trace(func_name, log_path, prog_path, data_path, timeout=False)
```

The instruction trace includes:
- Instruction addresses and opcodes
- Memory access information (read/write addresses and sizes)
- Register values for specific instructions

Sources:
- [utils.py:508-517](utils.py:508-517)
- [pin_tools.py:281-306](pin_tools.py:281-306)
- [MyPinTool/InstTrace.cpp:40-105](MyPinTool/InstTrace.cpp:40-105)

### Memory Access Tracing

Memory access tracing is essential for understanding data flow in neural network operations. Separate traces are collected for memory reads and writes.

```python
# Collect memory read trace
mem_read_log(mem_read_log_path, start_addr, end_addr, prog_path, data_path)

# Collect memory write trace
mem_write_log(mem_write_log_path, start_addr, end_addr, prog_path, data_path, timeout=False)
```

Sources:
- [utils.py:590-591](utils.py:590-591)
- [pin_tools.py:223-278](pin_tools.py:223-278)
- [MyPinTool/MemoryRead.cpp:58-82](MyPinTool/MemoryRead.cpp:58-82)
- [MyPinTool/MemoryWrite.cpp:79-105](MyPinTool/MemoryWrite.cpp:79-105)

## Trace Filtering with Reverse Taint Analysis

The raw execution traces contain far more information than needed for DNN decompilation. The system uses reverse taint analysis to filter traces and focus on relevant operations.

```mermaid
flowchart LR
    subgraph "Reverse Taint Analysis"
        direction TB
        
        input["Raw Traces"] --> reverse["Reverse Trace Order"]
        reverse --> init["Initialize Taint State"]
        init --> |"for each instruction"| analyze["Analyze Instruction"]
        
        analyze --> check{"Is output\ntainted?"}
        check --> |"Yes"| keep["Keep Instruction"]
        check --> |"No"| next["Next Instruction"]
        
        keep --> update["Update Taint State\n- Untaint destinations\n- Taint sources"]
        update --> next
        
        next --> |"More instructions"| analyze
        next --> |"Done"| output["Filtered Traces"]
    end
```

### Trace Reversal

The system first reverses the execution trace to perform backward taint analysis, starting from outputs and tracing back to inputs.

```python
# Reverse the trace logs
reverse_trace(original_trace, new_trace)
```

Sources:
- [trace_filter.py:73-79](trace_filter.py:73-79)
- [pin_tools.py:444-457](pin_tools.py:444-457)

### Taint Propagation

The reverse taint analysis tracks "tainted" memory locations and registers that contribute to the output. Each instruction is evaluated to determine how it affects the taint state.

```python
# Initialize taint state
tainted_regs = set()
tainted_mems = set()

# Example taint propagation for MOV instruction
if op1 in tainted_regs:  # If destination is tainted
    kept_flag = True
    unset_common_regs(op1)  # Remove taint from destination
    tainted_mems.add(m_addr)  # Taint the source memory
```

Sources:
- [trace_filter.py:180-192](trace_filter.py:180-192)
- [trace_filter.py:511-547](trace_filter.py:511-547)

### Instruction Handlers

The system has specialized handlers for different instruction types to accurately model taint propagation:

| Instruction Type | Handler | Description |
|-----------------|---------|-------------|
| `mov`, `lea` | `handle_mov` | Transfer taint from source to destination |
| `xor`, `pxor` | `handle_xor` | Special case for register clearing via self-xor |
| `add`, `sub`, `mul` | `handle_arith` | Arithmetic operations that propagate taint |
| Vector Instructions | `handle_two`, `handle_two_arith` | For SIMD operations on XMM/YMM registers |
| Function Calls | `set_call_state` | Set standard calling convention registers as tainted |

Sources:
- [trace_filter.py:511-781](trace_filter.py:511-781)

## Memory Region Analysis

After trace filtering, the system analyzes memory access patterns to identify important memory regions that correspond to inputs, weights, and outputs.

### Memory Slicing

Memory slicing groups contiguous memory addresses accessed during execution into logical regions.

```python
# Group memory accesses into contiguous regions
def memory_slices(mem_read_trace: str):
    # Parse memory addresses and sizes from trace
    # Group contiguous addresses into slices
    # Merge overlapping regions
    # Return list of memory regions as (start_addr, end_addr) tuples
```

Sources:
- [mem_slices.py:9-106](mem_slices.py:9-106)

### Memory Region Filtering

The system filters memory regions to differentiate between inputs, weights, and outputs by analyzing read and write patterns.

```python
# Filter read memory regions based on write regions
def filter_mem_regions(mem_read_regions: list, mem_write_regions: list, keep_overlap=False):
    # Remove or preserve regions that overlap with write regions
    # Return filtered list of read memory regions
```

Sources:
- [mem_slices.py:108-136](mem_slices.py:108-136)
- [utils.py:594-598](utils.py:594-598)

## Random Address Selection for Taint Analysis

A critical part of the trace filtering process is selecting appropriate memory addresses as starting points for reverse taint analysis.

```mermaid
flowchart TD
    subgraph "Random Address Selection"
        direction TB
        
        start["Start"] --> log["Generate Memory Write Log"]
        log --> regions["Identify Memory Regions"]
        
        regions --> output_region["Identify Output Region"]
        output_region --> random["Select Random Address\nin Output Region"]
        random --> return["Return Address for Taint Analysis"]
    end
```

The system selects a random address within the output memory region of a function as the starting point for reverse taint analysis:

```python
def pick_rand_addr(func_asm_path, prog_path, in_data, mem_write_log_path, compiler, func_type, func_info=[]):
    # Generate memory write trace
    utils.mem_write_log(mem_write_log_path, start_addr, end_addr, prog_path, in_data)
    
    # Identify memory regions from the trace
    write_mem_regions = utils.memory_slices(mem_write_log_path)
    
    # Find output memory region based on compiler type or function info
    out_mem = identify_output_region(write_mem_regions, compiler, func_info)
    
    # Select a random 4-byte aligned address within the output region
    rnd_addr = random.randrange(out_mem[0], out_mem[1], 4)
    rnd_addr = hex(rnd_addr)
    
    return rnd_addr, loop_size
```

Sources:
- [trace_filter.py:82-129](trace_filter.py:82-129)

## Integration with Decompilation Pipeline

The trace collection and filtering system is the first major stage in the BTD decompilation pipeline. It provides the foundation for subsequent symbolic execution, shape recovery, and parameter extraction.

```mermaid
flowchart LR
    subgraph "Decompilation Pipeline"
        direction LR
        
        trace_collection["Trace Collection\n& Filtering"] --> symbolic["Symbolic\nExecution"]
        symbolic --> shape["Shape\nRecovery"]
        shape --> params["Parameter\nExtraction"]
        params --> rebuild["Model\nRebuilding"]
    end
    
    subgraph "Trace Collection Components"
        direction TB
        
        func_trace["Function Call\nTracing"] --> identify["Identify Neural\nNetwork Operators"]
        identify --> memory_trace["Memory Access\nTracing"]
        memory_trace --> filter["Reverse Taint\nAnalysis"]
        filter --> memory_regions["Memory Region\nAnalysis"]
    end
    
    "Trace Collection Components" -.- trace_collection
```

The main integration points are:

1. **Function Call Trace Analysis**: Identifies operator functions and their input/output relationships
   ```python
   output_dict, topology_list = print_input_id(trace_log_path, compiler, addr2param, config_path)
   ```

2. **Shape Recovery Preparation**: Prepares memory trace data for the shape recovery process
   ```python
   recover_shape_tvm(func_name, exp_log_path, mem_read_log_path, mem_write_log_path, prog_path, in_data, func_type)
   ```

Sources:
- [utils.py:224-371](utils.py:224-371)
- [utils.py:713-790](utils.py:713-790)

## Compiler-Specific Handling

The trace collection and filtering system adapts to different compiler-specific patterns in TVM and Glow.

| Compiler | Function Tracing | Memory Access Patterns | Special Handling |
|----------|------------------|------------------------|------------------|
| TVM | `fused_rdi` for fused operators, `func_call_trace` for others | Uses specialized vector operations heavily | Handles fused operations, separates inputs and weights |
| Glow | `fun_call_rdi_rsi` for standard operators | Uses more straightforward memory access patterns | Needs to handle insert/extract tensor operations |

Sources:
- [utils.py:110-130](utils.py:110-130)
- [utils.py:713-790](utils.py:713-790)
- [trace_filter.py:66-70](trace_filter.py:66-70)

## Implementation Details

### Key Classes and Functions

| Component | Key Functions | Purpose |
|-----------|--------------|---------|
| `pin_tools.py` | `func_call_trace`, `inst_trace_log`, `mem_read_log`, `mem_write_log` | Interfaces to Intel PIN tools |
| `utils.py` | `get_funcs_trace`, `print_layer_label_tvm`, `print_input_id`, `generate_inst_trace` | Orchestrates trace collection process |
| `trace_filter.py` | `reverse_taint`, `handle_inst`, various instruction handlers | Implements reverse taint analysis |
| `mem_slices.py` | `memory_slices`, `filter_mem_regions` | Analyzes memory regions |

### Trace Types and Formats

| Trace Type | Format | Purpose |
|------------|--------|---------|
| Function Call Trace | `addr: param1, param2, ...` | Records function calls and parameters |
| Instruction Trace | `addr: opcode operands`, followed by memory access info | Records instruction execution |
| Memory Read/Write Trace | `addr,size` (one per line) | Records memory accesses |
| Filtered Trace | Same as instruction trace but only relevant instructions | Input to symbolic execution |

Sources:
- [utils.py:508-517](utils.py:508-517)
- [trace_filter.py:262-327](trace_filter.py:262-327)

## Performance Considerations

The trace collection and filtering process can be resource-intensive, especially for large models. The system includes several optimizations:

1. **Early Stopping**: For functions with repetitive patterns (e.g., convolutions), tracing can stop after the first iteration
   ```python
   def get_early_stop(asm_path: str, compiler='glow', func_type='conv'):
       # Analyze assembly to find the outermost loop
       # If loop count > 16, return the address to stop at
   ```

2. **Timeout Mechanism**: Prevents excessive tracing time for complex functions
   ```python
   # Use timeout flag to limit tracing time
   inst_trace_log(log_path, start_addr, end_addr, prog_path, data_path, timeout=True)
   ```

3. **Memory Region Clustering**: Efficiently groups memory accesses to reduce analysis complexity
   ```python
   # Merge adjacent and overlapping memory regions
   new_mem_objs = []
   for old_obj in old_mem_objs:
       if len(new_mem_objs) == 0:
           new_mem_objs.append(old_obj)
       elif old_obj[0] <= new_mem_objs[-1][1] < old_obj[1]:
           new_mem_objs[-1] = (new_mem_objs[-1][0], old_obj[1])
   ```

Sources:
- [trace_filter.py:16-46](trace_filter.py:16-46)
- [pin_tools.py:293-297](pin_tools.py:293-297)
- [mem_slices.py:80-92](mem_slices.py:80-92)

---

# Page: Symbolic Execution Engine

# Symbolic Execution Engine

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [config.py](config.py)
- [explain.py](explain.py)
- [mem_slices.py](mem_slices.py)
- [pin_tools.py](pin_tools.py)
- [se_engine.py](se_engine.py)
- [trace_filter.py](trace_filter.py)
- [utils.py](utils.py)

</details>



The Symbolic Execution Engine is a core component of the BTD (DNN Executables Decompiler) system, responsible for analyzing instruction traces collected from DNN executables to derive symbolic expressions that describe memory and register states. These expressions help recover the computational patterns that reveal operator types, parameters, and dimensions of neural network layers. This page documents the design and functionality of the lightweight symbolic execution engine implemented in `se_engine.py`.

For information about trace collection before symbolic execution, see [Trace Collection and Filtering](#4.1). For information about how the results of symbolic execution are used to recover shapes, see [Shape Recovery Heuristics](#4.3).

## Purpose and Design Philosophy

The symbolic execution engine in BTD is designed to be "lightweight" - focused on tracking memory operations and arithmetic computations relevant to neural network operators rather than performing full-fledged symbolic execution of the entire program. It processes instruction traces generated from PIN-based dynamic instrumentation to synthesize symbolic expressions that represent the data flow in DNN operators.

```mermaid
flowchart LR
    subgraph "Symbolic Execution Workflow"
        direction LR
        trace["Instruction Trace"] --> parser["Trace Parser"]
        parser --> symexec["Symbolic Executor"]
        symexec --> expressions["Symbolic Expressions"]
        
        subgraph "Memory and Register Models"
            memstate["Memory State Dictionary"]
            regstate["Register State Dictionary"]
            xmmregs["XMM/YMM Register State"]
        end
        
        expressions --> shaperecovery["Shape Recovery"]
    end
```

Sources: [se_engine.py:169-399](). [utils.py:520-527]()

## Architecture

The symbolic execution engine consists of three main components:

1. **Trace Parser** - Interprets execution traces from PIN tools
2. **Memory and Register Models** - Maintains symbolic state of memory and registers
3. **Instruction Handlers** - Processes different types of assembly instructions

### Memory and Register Models

The engine maintains three main state dictionaries:

1. **Memory State (`mem_state`)** - Maps memory addresses to symbolic expressions
2. **General-Purpose Register State (`reg_state`)** - Maps register names to symbolic expressions
3. **XMM/YMM Register State (`xmm_regs`)** - Maps SIMD register names to symbolic expressions

```mermaid
classDiagram
    class MemoryModel {
        +dict mem_state
        +set_mem(value, addr, size)
        +check_mem(value, addr, size)
        +remove_overlap_mem(addr, size)
        +check_sub_mem(addr, size)
        +check_merge_mem(addr, size)
    }
    
    class RegisterModel {
        +dict reg_state
        +set_reg(reg_name, value)
        +reg_arith(reg_name)
        +reg2reg(reg1, reg2)
        +reg2mem(reg_name, mem_addr, size)
        +mem2reg(reg_name, mem_addr, size)
    }
    
    class SIMDRegisterModel {
        +dict xmm_regs
        +set_xmm(xmm_name, value)
        +xmm2xmm(xmm1, xmm2)
        +xmm2mem(xmm_name, mem_addr, size)
        +mem2xmm(xmm_name, mem_addr, size)
        +xmm_mul_xmm(xmm1, xmm2)
        +xmm_add_xmm(xmm1, xmm2, size)
    }
    
    MemoryModel -- RegisterModel
    RegisterModel -- SIMDRegisterModel
```

Sources: [se_engine.py:88-122](). [se_engine.py:408-623]()

## Workflow

The symbolic execution process follows these steps:

1. Initialize memory and register state dictionaries
2. Read an instruction trace log line by line
3. For each instruction:
   - Parse the instruction and its operands
   - Update memory/register states based on instruction semantics
   - Track the flow of values through symbolic expressions
4. Output symbolic expressions for memory addresses

The main function driving this process is `lightweight_SymEx`:

```mermaid
flowchart TD
    start["lightweight_SymEx"] --> init["Initialize State Dictionaries"]
    init --> read["Read Instruction Trace"]
    read --> loop["For Each Instruction"]
    loop --> parse["Parse Instruction"]
    parse --> dispatch["Dispatch to Handler"]
    dispatch --> update["Update Memory/Register State"]
    update --> more{{"More Instructions?"}}
    more -- "Yes" --> loop
    more -- "No" --> output["Output Expressions"]
    
    subgraph "Handler Dispatch"
        mov["handle_mov"]
        lea["handle_lea"]
        arithmetic["handle_arith"]
        simd["SIMD Handlers"]
        call["Function Call Handlers"]
    end
    
    dispatch --- mov
    dispatch --- lea
    dispatch --- arithmetic
    dispatch --- simd
    dispatch --- call
```

Sources: [se_engine.py:169-399](). [utils.py:520-527]()

### Instruction Trace Format

The instruction trace processed by the symbolic execution engine has a specific format:

```
<instruction_address>: <instruction_mnemonic> <operands>
<memory_access_type>: <memory_address>, <memory_size>
<value>: <memory_value>
```

Example:
```
0x4005a0: movss xmm0, [rsi+0x8]
R: 0x7f8001234508, 4
V: 0x3f800000
```

The symbolic execution engine parses these lines to extract instruction information and memory access details.

Sources: [se_engine.py:13-83](). [pin_tools.py:280-306]()

## Instruction Handlers

The engine implements custom handlers for different types of instructions:

### Memory and Register Instructions

- `handle_mov`: Handles move operations between registers and memory
- `handle_lea`: Handles load effective address operations
- `handle_arith`: Handles arithmetic operations like add, subtract, multiply, etc.

### SIMD Instructions

BTD's symbolic execution engine has extensive support for SIMD instructions which are crucial for DNN computation:

| Instruction Type | Handler | Description |
|-----------------|---------|-------------|
| Vector Move | `handle_movaps`, `handle_movss` | Move data between XMM/YMM registers and memory |
| Vector Arithmetic | `handle_vaddss`, `handle_vmulss` | Vector addition, multiplication |
| Fused Multiply-Add | `handle_vfmadd_ss` | Fused multiply-add operations |
| Vector Compare | `handle_vminss`, `handle_vmaxss` | Vector minimum/maximum operations |
| Vector Shuffle | `handle_vunpcklp`, `handle_vunpckhp` | Vector unpacking operations |

Sources: [se_engine.py:222-321](). [se_engine.py:626-696]()

### External Function Handling

The engine simulates the effects of certain external function calls:

- `handle_memset`: Simulates memory initialization
- `handle_expf`: Simulates exponential function
- `handle_powf`: Simulates power function

This allows the system to track computations that involve library functions commonly used in neural network operations.

Sources: [se_engine.py:128-147](). [se_engine.py:326-351]()

## Expression Representation

The symbolic expressions generated by the engine represent how values are computed. These expressions are strings that follow a simple syntax:

- Memory reference: `"0x7f8001234508,4"`
- Mathematical operations: `"(xmm0 + xmm1)"`, `"(rax * rcx)"` 
- Complex operations: `"sub(0x7f8001234508,16)"`, `"min(xmm0, xmm1)"`

```mermaid
flowchart LR
    subgraph "Expression Construction"
        direction TB
        mem["Memory Reference"] --> expr["Expression"]
        reg["Register Reference"] --> expr
        op["Operator (+, -, *, /)"] --> expr
        func["Function (min, max, sub)"] --> expr
        expr --> complex["Complex Expression"]
    end
    
    subgraph "Usage in Shape Recovery"
        expr2["Expression"] --> analyze["Pattern Analysis"]
        analyze --> shape["Layer Shape Inference"]
    end
    
    complex --> expr2
```

Sources: [se_engine.py:385-398](). [explain.py:73-125]()

## Integration with the Decompilation Pipeline

The symbolic execution engine is part of a larger decompilation pipeline:

```mermaid
flowchart LR
    trace["Trace Collection"] --> filter["Trace Filtering"]
    filter --> symexec["Symbolic Execution"]
    symexec --> shape["Shape Recovery"]
    shape --> param["Parameter Extraction"]
    
    subgraph "Symbolic Execution"
        direction TB
        parse2["Parse Trace"] --> model["Update Models"]
        model --> expr2["Generate Expressions"]
    end
```

1. **Integration with Dynamic Instrumentation**: 
   - The engine consumes traces produced by PIN tools
   - Controlled by `generate_inst_trace` and `generate_symbolic_expression` functions in `utils.py`

2. **Integration with Shape Recovery**: 
   - Output expressions are analyzed by functions in `explain.py`
   - Used to infer layer dimensions and operator types

Sources: [utils.py:508-527](). [utils.py:562-664](). [utils.py:713-790]()

## Usage

The symbolic execution engine is typically invoked through the `generate_symbolic_expression` function in `utils.py`:

```python
# Generate instruction trace
generate_inst_trace(func_name, tmp_log_path, prog_path, in_data)

# Run symbolic execution
generate_symbolic_expression(func_name, tmp_log_path, exp_log_path)
```

This generates symbolic expressions in `exp_log_path` that can be analyzed by shape recovery functions.

### Example Workflow

For a complete decompilation workflow including symbolic execution:

1. **Prepare function assembly**:
   - Extract function assembly from binary
   - Store in a file (e.g., `func_name.txt`)

2. **Generate instruction trace**:
   - Use PIN to trace execution
   - Store trace in a log file

3. **Run symbolic execution**:
   - Process trace to generate expressions
   - Store expressions in a log file

4. **Recover shape information**:
   - Analyze expressions to infer dimensions
   - Store recovered shapes for model rebuilding

```mermaid
sequenceDiagram
    participant Utils as "utils.py"
    participant PinTools as "pin_tools.py"
    participant SE as "se_engine.py"
    participant Explain as "explain.py"
    
    Utils->>PinTools: generate_inst_trace()
    PinTools-->>Utils: instruction_trace.log
    Utils->>SE: lightweight_SymEx()
    SE-->>Utils: symbolic_expressions.log
    Utils->>Explain: recover_shape_tvm()/recover_shape()
    Explain-->>Utils: layer_dimensions
```

Sources: [utils.py:508-527](). [utils.py:562-664](). [utils.py:797-833]()

## Limitations and Optimizations

The symbolic execution engine has several limitations and optimizations:

1. **Lightweight Approach**: 
   - Only tracks operations relevant to neural network computations
   - Not a complete symbolic execution of all program behavior

2. **Memory Management**:
   - Uses a simple memory model with overlap detection
   - Optimized for expression pattern recognition rather than precise memory analysis

3. **Instruction Support**:
   - Focused on instructions common in DNN computations (SIMD, vector operations)
   - Limited support for control flow (jumps, branches)

4. **Performance Optimizations**:
   - Maximum instruction limit (`max_inst_num`)
   - Memory region merging to reduce state space

Sources: [se_engine.py:169-399](). [mem_slices.py:9-136]()

## References

- [Trace Collection and Filtering](#4.1)
- [Shape Recovery Heuristics](#4.3)
- [Parameter Extraction](#4.4)

---

# Page: Shape Recovery Heuristics

# Shape Recovery Heuristics

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [config.py](config.py)
- [decompile_eval.sh](decompile_eval.sh)
- [evaluation/fasttext_embedding_tvm_v07_O0/embedding_tvmO0_decompile.py](evaluation/fasttext_embedding_tvm_v07_O0/embedding_tvmO0_decompile.py)
- [evaluation/fasttext_embedding_tvm_v07_O0/embedding_tvmO0_rebuild.py](evaluation/fasttext_embedding_tvm_v07_O0/embedding_tvmO0_rebuild.py)
- [evaluation/resnet18_tvm_v07_O0/resnet18_tvm_O0_decompile.py](evaluation/resnet18_tvm_v07_O0/resnet18_tvm_O0_decompile.py)
- [evaluation/resnet18_tvm_v07_O0/resnet18_tvm_O0_rebuild.py](evaluation/resnet18_tvm_v07_O0/resnet18_tvm_O0_rebuild.py)
- [evaluation/shufflenet_tvm_v07_O0/shufflenet_tvm_O0_decompile.py](evaluation/shufflenet_tvm_v07_O0/shufflenet_tvm_O0_decompile.py)
- [evaluation/vgg16_tvm_v07_O0/vgg16_tvm_O0_decompile.py](evaluation/vgg16_tvm_v07_O0/vgg16_tvm_O0_decompile.py)
- [evaluation/vgg16_tvm_v07_O0/vgg16_tvm_O0_rebuild.py](evaluation/vgg16_tvm_v07_O0/vgg16_tvm_O0_rebuild.py)
- [explain.py](explain.py)
- [mem_slices.py](mem_slices.py)
- [pin_tools.py](pin_tools.py)
- [se_engine.py](se_engine.py)
- [trace_filter.py](trace_filter.py)
- [utils.py](utils.py)

</details>



The Shape Recovery Heuristics component of the DNN decompiler system is responsible for inferring the structural dimensions (shapes) of neural network layers from execution traces and memory access patterns. This module operates after symbolic execution and serves as a critical step in reconstructing a complete, executable neural network from a binary.

For information about extracting parameters after shapes are recovered, see [Parameter Extraction](#4.4).

## Overview of Shape Recovery in the Decompilation Process

Shape recovery takes the raw data from dynamic execution traces and symbolic execution results and applies specialized heuristics to determine key structural information about each layer, including:

- Input dimensions (e.g., batch size, channels, height, width)
- Output dimensions
- Kernel/filter dimensions for convolutional layers
- Padding and stride values
- Channel configurations

```mermaid
flowchart TD
    subgraph "Shape Recovery Process"
        direction TB
        
        exec_trace["Execution Trace"] --> symex["Symbolic Execution"]
        symex --> mem_patterns["Memory Access Patterns"]
        mem_patterns --> heuristics["Shape Recovery Heuristics"]
        
        heuristics --> conv["Convolutional Layer Heuristics"]
        heuristics --> dense["Dense Layer Heuristics"]
        heuristics --> pool["Pooling Layer Heuristics"]
        heuristics --> other["Other Layer Heuristics"]
        
        conv --> shapes["Recovered Shapes"]
        dense --> shapes
        pool --> shapes
        other --> shapes
    end
```

Sources: [utils.py:534-670](). [explain.py:1-780]()

## Core Components and Function Flow

The shape recovery mechanism is primarily implemented in two files:
- `explain.py` - Contains specialized heuristics for different layer types
- `utils.py` - Orchestrates the recovery process and provides utility functions

```mermaid
flowchart LR
    subgraph "Shape Recovery Components"
        direction LR
        utils["utils.py\nOrchestration"] --> recover["recover_shape()\nrecover_shape_tvm()"]
        recover --> explain["explain.py\nHeuristics"]
        explain --> conv_heur["Conv2D Heuristics"]
        explain --> dense_heur["Dense Heuristics"]
        explain --> pool_heur["Pooling Heuristics"]
        explain --> other_heur["Other Layer Heuristics"]
        
        mem_slices["mem_slices.py\nMemory Region Analysis"] --> recover
    end
```

Sources: [utils.py:562-790](). [explain.py:302-503](). [explain.py:570-700]()

## Memory Access Pattern Analysis

Shape recovery relies heavily on analyzing memory access patterns obtained from execution traces. The system leverages the fact that neural network operations follow predictable memory access patterns that reflect the underlying tensor dimensions.

### Memory Region Identification

The first step is to identify memory regions associated with inputs, weights, and outputs:

```mermaid
flowchart TD
    subgraph "Memory Region Analysis"
        direction TB
        
        trace["Execution Trace"] --> mem_read["Memory Read Regions"]
        trace --> mem_write["Memory Write Regions"]
        
        mem_read --> filter["Filter Memory Regions"]
        mem_write --> filter
        
        filter --> in_mem["Input Memory Region"]
        filter --> weight_mem["Weight Memory Region"]
        filter --> out_mem["Output Memory Region"]
        
        in_mem --> dims["Infer Dimensions"]
        weight_mem --> dims
        out_mem --> dims
    end
```

Sources: [utils.py:590-605](). [mem_slices.py:9-105](). [explain.py:19-47]()

## Layer-Specific Heuristics

### Convolutional Layer Heuristics

For convolutional layers, the system analyzes memory access patterns to infer filter shapes, input shapes, and output shapes. It uses specific heuristics based on memory offsets and region sizes.

#### TVM Convolutional Layer Heuristics

```mermaid
flowchart TD
    subgraph "TVM Conv2D Shape Recovery"
        direction TB
        
        exp["Choose Symbolic Expression"] --> offsets["Extract Memory Access Offsets"]
        offsets --> pattern["Identify Striding Pattern"]
        pattern --> filter_dim["Infer Filter Dimensions"]
        filter_dim --> in_shape["Infer Input Shape"]
        filter_dim --> out_shape["Infer Output Shape"]
        
        mem_size["Analyze Memory Region Sizes"] --> channel_dim["Infer Channel Dimensions"]
        channel_dim --> filter_dim
    end
```

The TVM Conv2D heuristics follow these steps:
1. Analyze offsets between memory accesses to determine filter dimensions
2. Use the memory region sizes to infer channel dimensions
3. Calculate input and output shapes based on filter dimensions and strides
4. For optimized binaries, extract layout information

Sources: [explain.py:302-500](). [utils.py:713-757]()

#### Glow Convolutional Layer Heuristics

Glow-compiled binaries use different memory access patterns, requiring specialized heuristics:

```mermaid
flowchart TD
    subgraph "Glow Conv2D Shape Recovery"
        direction TB
        
        stride_pad["Try Different Stride/Padding Values"] --> filter_shape["Infer Filter Shape"]
        filter_shape --> input_shape["Infer Input Shape"]
        input_shape --> output_shape["Infer Output Shape"]
        
        check_activation["Check for Fused Activation"] --> activation["Identify Activation Type"]
    end
```

Sources: [utils.py:600-633](). [explain.py:1200-1300]()

### Dense (Fully Connected) Layer Heuristics

For dense layers, the system infers input and output dimensions based on memory region sizes and access patterns:

```mermaid
flowchart LR
    subgraph "Dense Layer Shape Recovery"
        direction TB
        
        read_mem["Read Memory Regions"] --> weight_region["Identify Weight Region"]
        weight_region --> matrix_dim["Infer Matrix Dimensions"]
        
        write_mem["Write Memory Regions"] --> output_region["Identify Output Region"]
        output_region --> output_size["Infer Output Size"]
        
        matrix_dim --> dense_shape["Dense Layer Shape\n(input_size, output_size)"]
        output_size --> dense_shape
    end
```

Sources: [utils.py:634-637](). [utils.py:758-762](). [explain.py:1380-1450]()

### Pooling Layer Heuristics

Pooling layer heuristics focus on determining kernel size and stride:

```mermaid
flowchart TD
    subgraph "Pooling Layer Shape Recovery"
        direction TB
        
        exp["Analyze Symbolic Expressions"] --> kernel["Infer Kernel Size"]
        exp --> stride["Infer Stride"]
        
        mem_regions["Analyze Memory Regions"] --> in_out_ratio["Calculate Input/Output Ratio"]
        in_out_ratio --> kernel
        in_out_ratio --> stride
    end
```

Sources: [utils.py:652-657](). [utils.py:770-774](). [explain.py:1800-1900]()

## Special Cases and Optimizations

### Handling Optimized Binaries

The shape recovery process includes special handling for optimized binaries (e.g., TVM with O3 optimization). In these cases, additional layout information is extracted:

```mermaid
flowchart TD
    subgraph "Handling Optimized Binaries"
        direction TB
        
        optimized["Detect Optimized Binary"] --> layout["Extract Layout Information"]
        layout --> transpose["Infer Transposed Layouts"]
        transpose --> reshape["Infer Reshape Operations"]
        
        weight_packing["Detect Weight Packing"] --> find_blocks["Identify Computation Blocks"]
        find_blocks --> layout_shape["Recover Layout Shape"]
    end
```

Sources: [explain.py:460-496](). [utils.py:740-757]()

### Handling Special Layer Configurations

Special configurations like group convolutions and 1x1 convolutions have dedicated handling:

```mermaid
flowchart TD
    subgraph "Special Layer Configurations"
        direction TB
        
        detect["Detect Layer Type"] --> group_conv["Group Convolution"]
        detect --> conv_1x1["1x1 Convolution"]
        detect --> other["Other Special Cases"]
        
        group_conv --> special_heur["Apply Specialized Heuristics"]
        conv_1x1 --> kernel_1_1["Apply kernel_1_1 Function"]
        other --> fallback["Use Fallback Heuristics"]
    end
```

Sources: [explain.py:395-419](). [explain.py:537-569]()

## Validation and Refinement

The shape recovery process includes validation steps to ensure the inferred shapes are reasonable:

```mermaid
flowchart LR
    subgraph "Shape Validation"
        direction TB
        
        infer["Initial Shape Inference"] --> validate["Validate Shapes"]
        validate --> reasonable{Is Reasonable?}
        
        reasonable -->|Yes| return["Return Shapes"]
        reasonable -->|No| adjust["Adjust Heuristics"]
        adjust --> retry["Retry with Different Parameters"]
        retry --> validate
    end
```

Sources: [explain.py:457-458](). [utils.py:745-756]()

## Integration with the Decompilation Pipeline

The shape recovery component is integrated into the overall decompilation pipeline through the `utils.py` module, which orchestrates the process:

```mermaid
flowchart TD
    subgraph "Integration with Decompilation Pipeline"
        direction TB
        
        trace_filter["trace_filter.py\nTrace Filtering"] --> utils["utils.py\nOrchestration"]
        se_engine["se_engine.py\nSymbolic Execution"] --> utils
        
        utils --> recover_shape["recover_shape()/recover_shape_tvm()"]
        recover_shape --> explain["explain.py\nHeuristics"]
        
        explain --> shapes["Recovered Shapes"]
        shapes --> topo["Network Topology"]
        shapes --> rebuild["Model Rebuilding"]
    end
```

Sources: [utils.py:15-20](). [utils.py:562-780](). [decompile_eval.sh:1-40]()

## Compiler-Specific Considerations

### TVM-Specific Heuristics

TVM-compiled binaries have specific memory layouts and access patterns:

- Memory access in TVM follows predictable patterns reflecting the tensor dimensions
- Special handling for fused operators in TVM
- Different approaches for O0 vs O3 optimization levels

Sources: [utils.py:713-790](). [explain.py:303-500]()

### Glow-Specific Heuristics

Glow-compiled binaries require different approaches:

- Often requires trying multiple stride and padding values
- Different memory layout for tensors
- Special handling for operations like insert_tensor and extract_tensor

Sources: [utils.py:600-670](). [explain.py:1200-1300]()

## Key Heuristic Techniques

The shape recovery process employs several key heuristic techniques:

1. **Memory offset analysis**: Analyzing the pattern of offsets between memory accesses to infer dimensions
2. **Memory region size analysis**: Using the size of memory regions to determine tensor dimensions
3. **Stride inference**: Detecting stride patterns in memory accesses
4. **Layout inference**: Recovering tensor layouts from access patterns
5. **Filter shape inference**: Specialized techniques for determining convolutional filter shapes
6. **Special case detection**: Identifying and handling special layer configurations

Sources: [explain.py:302-500](). [explain.py:570-700]()

## Conclusion

The Shape Recovery Heuristics component is a critical part of the DNN decompiler system, bridging the gap between low-level execution traces and high-level neural network structure. By applying specialized heuristics to memory access patterns and symbolic execution results, it successfully recovers the shapes and configurations of various neural network layers, enabling the subsequent parameter extraction and model rebuilding steps.

---

# Page: Parameter Extraction

# Parameter Extraction

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [config.py](config.py)
- [evaluation/fasttext_embedding_tvm_v07_O3/embedding_tvmO3_decompile.py](evaluation/fasttext_embedding_tvm_v07_O3/embedding_tvmO3_decompile.py)
- [evaluation/fasttext_embedding_tvm_v07_O3/embedding_tvmO3_rebuild.py](evaluation/fasttext_embedding_tvm_v07_O3/embedding_tvmO3_rebuild.py)
- [evaluation/resnet18_tvm_v07_O3/resnet18_tvm_O3_decompile.py](evaluation/resnet18_tvm_v07_O3/resnet18_tvm_O3_decompile.py)
- [evaluation/resnet18_tvm_v07_O3/resnet18_tvm_O3_rebuild.py](evaluation/resnet18_tvm_v07_O3/resnet18_tvm_O3_rebuild.py)
- [evaluation/vgg16_tvm_v07_O3/vgg16_tvm_O3_decompile.py](evaluation/vgg16_tvm_v07_O3/vgg16_tvm_O3_decompile.py)
- [evaluation/vgg16_tvm_v07_O3/vgg16_tvm_O3_rebuild.py](evaluation/vgg16_tvm_v07_O3/vgg16_tvm_O3_rebuild.py)
- [explain.py](explain.py)
- [mem_slices.py](mem_slices.py)
- [pin_tools.py](pin_tools.py)
- [se_engine.py](se_engine.py)
- [trace_filter.py](trace_filter.py)
- [utils.py](utils.py)

</details>



This page details the process of extracting model parameters (weights and biases) from compiled deep neural network (DNN) binaries in the BTD decompiler system. Parameter extraction is a critical step that occurs after shape recovery and network topology have been established, as it enables the reconstruction of functionally equivalent models.

For information about shape recovery, see [Shape Recovery Heuristics](#4.3). For general information about the decompilation pipeline, see [Core Decompilation Pipeline](#2.1).

## Overview of Parameter Extraction Process

The parameter extraction process leverages the knowledge about memory addresses and layer shapes obtained during previous decompilation steps to precisely locate and dump model parameters from the DNN binary's memory space.

```mermaid
flowchart TD
    subgraph "Parameter Extraction Pipeline"
        direction LR
        
        input["Identified Memory Addresses
        Layer Shapes
        Function Address Mappings"] --> locate["Memory Address 
        Location"]
        
        locate --> dump["Memory Dumping with PIN"]
        
        dump --> convert["Conversion from Binary
        to Floating Point"]
        
        convert --> reshape["Reshape Parameters
        Based on Layer Dimensions"]
        
        reshape --> output["Parameter JSON Files
        (Weights & Biases)"]
    end
```

Sources: 
- [utils.py:795-906]()
- [evaluation/resnet18_tvm_v07_O3/resnet18_tvm_O3_decompile.py:194-256]()
- [evaluation/fasttext_embedding_tvm_v07_O3/embedding_tvmO3_decompile.py:89-102]()

## Memory Address Identification

Before extracting parameters, the system needs to identify the memory addresses where parameters are stored. This is achieved through a combination of dynamic instrumentation, trace analysis, and knowledge about the computational graph.

```mermaid
flowchart TD
    subgraph "Memory Address Identification"
        direction TB
        
        func_trace["Function Call Trace"] --> addr2param["addr2param Dictionary
        Maps Node IDs to Addresses"]
        
        func_meta["Function Metadata"] --> id_mem["Identify Memory Regions
        for Parameters"]
        
        addr2param --> id_mem
        
        id_mem --> dump_points["Generate Dump Points
        For Each Parameter Set"]
    end
```

For weights and biases, the system analyzes function call traces to identify the right memory addresses using the `addr2param` dictionary, which maps node IDs to memory addresses associated with the parameters.

Sources:
- [utils.py:217-221]()
- [utils.py:479-481]()
- [evaluation/resnet18_tvm_v07_O3/resnet18_tvm_O3_decompile.py:201-247]()

## Parameter Dumping

Once memory addresses are identified, the system uses Intel PIN-based tools to dump memory contents at those addresses. Three variations of memory dumping functions are provided for different use cases:

1. `dump_dwords`: Dumps memory using a register number to obtain the base address
2. `dump_dwords_2`: Dumps memory using a specific data index
3. `dump_dwords_3`: Dumps memory directly from a specified address

```mermaid
flowchart LR
    subgraph "Parameter Dumping Process"
        direction TB
        
        prog["DNN Binary"] --> PIN["PIN Instrumentation Tools"]
        
        mem_loc["Memory Locations"] --> PIN
        
        PIN --> dump_funcs["Memory Dumping Functions
        dump_dwords
        dump_dwords_2
        dump_dwords_3"]
        
        dump_funcs --> raw_mem["Raw Memory Contents"]
    end
```

The key function interfaces for dumping are:

| Function | Primary Parameters | Usage |
|----------|-------------------|-------|
| `dump_dwords` | prog_path, inst_addr, dwords_len, reg_num | Dumps memory using register as pointer |
| `dump_dwords_2` | prog_path, inst_addr, dwords_len, data_index | Dumps memory using data index |
| `dump_dwords_3` | prog_path, inst_addr, dwords_len, dump_addr | Dumps memory at specific address |

Sources:
- [pin_tools.py:309-379]()
- [utils.py:793-906]()

## Parameter Conversion and Reconstruction

After dumping raw memory contents, the system must convert the raw binary data to floating-point values and reshape them according to the layer dimensions determined during shape recovery.

```mermaid
flowchart TD
    subgraph "Parameter Reconstruction"
        direction TB
        
        raw_mem["Raw Memory Contents"] --> convert["convert_dwords2float
        Binary to Float Conversion"]
        
        layer_shape["Layer Shape Information"] --> reshape["Reshape Parameters
        to Match Layer Dimensions"]
        
        convert --> reshape
        
        reshape --> json_format["Format and Store
        as JSON Files"]
    end
```

The `convert_dwords2float` function is critical in this process:

```
def convert_dwords2float(dwords_txt: str, float_len: int):
    def dw2fl(hex_str: str):
        return struct.unpack('!f', bytes.fromhex(hex_str))[0]
    
    dwords_lines = dwords_txt.split('\n')
    index = 0
    float_array = []
    while index < float_len:
        hex_str = dwords_lines[index].strip()
        if hex_str.startswith('0x') and len(hex_str) > 0:
            hex_str = hex_str[2:]
            float_array.append(dw2fl(hex_str))
        index += 1
    return float_array
```

This function reads raw hexadecimal data and converts it to floating-point values using `struct.unpack`. The result is an array of floating-point values that can be reshaped according to layer dimensions.

Sources:
- [pin_tools.py:389-402]()
- [evaluation/resnet18_tvm_v07_O3/resnet18_tvm_O3_decompile.py:201-256]()

## Parameter Organization by Layer Type

The parameter extraction process differs slightly based on the layer type. For example:

### Convolutional Layers
For convolutional layers, parameters include weights (filters) and biases. The process extracts:

1. Weights: Shaped as [out_channels, in_channels, kernel_height, kernel_width]
2. Biases: Shaped as [out_channels]

### Dense (Fully Connected) Layers
For dense layers, parameters include:

1. Weights: Shaped as [out_features, in_features]
2. Biases: Shaped as [out_features]

### Special Layer Handling
Some layers require special handling:

```mermaid
flowchart TD
    subgraph "Layer-Specific Parameter Extraction"
        direction LR
        
        id_layer["Identify Layer Type"] --> conv["Convolutional Layer"]
        id_layer --> dense["Dense Layer"]
        id_layer --> embedding["Embedding Layer"]
        
        conv --> conv_w["Extract Weights
        [out_ch, in_ch, k_h, k_w]"]
        conv --> conv_b["Extract Biases
        [out_ch]"]
        
        dense --> dense_w["Extract Weights
        [out_features, in_features]"]
        dense --> dense_b["Extract Biases
        [out_features]"]
        
        embedding --> emb_w["Extract Embeddings
        [vocab_size, embed_dim]"]
    end
```

Sources:
- [evaluation/resnet18_tvm_v07_O3/resnet18_tvm_O3_decompile.py:221-246]()
- [evaluation/fasttext_embedding_tvm_v07_O3/embedding_tvmO3_decompile.py:51-102]()

## End-to-End Parameter Extraction Example

Let's walk through an end-to-end parameter extraction process for a specific layer:

1. **Shape Determination**: First, the system determines the shapes of parameters for each layer using shape recovery techniques.

2. **Address Identification**: Next, it identifies memory addresses where parameters are stored.

3. **Dumping**: The system uses PIN tools to dump memory at those addresses.

4. **Conversion**: Raw binary data is converted to floating-point values.

5. **Reshaping**: The floating-point values are reshaped according to layer dimensions.

6. **Storage**: Parameters are stored in JSON files for later use in model rebuilding.

```mermaid
flowchart LR
    subgraph "End-to-End Parameter Extraction Workflow"
        direction TB
        
        recov_shape["Recover Layer Shapes
        utils.recover_shape_tvm()"] --> meta_data["Generate Metadata
        func_meta_data"]
        
        meta_data --> id_params["Identify Parameter Indices
        meta_data[6] = param_index"]
        
        id_params --> extract["Extract Parameters
        utils.extract_params_general()"]
        
        extract --> json_files["Store as JSON Files
        {layer_name}.{param_type}_{index}.json"]
    end
```

The code that orchestrates this process can be seen in model-specific decompilation scripts:

```python
# Simplified extraction example
for fun_data in func_meta_data:
    func_name = fun_data[0]      # Function name
    w_shape = fun_data[1]        # Weight shape
    dump_point = fun_data[2]     # Function address
    dump_addr = fun_data[3]      # Parameter address
    func_type = fun_data[4]      # Layer type
    
    # Extract and store parameters
    utils.extract_params_general(prog_path, in_data, w_shape, dump_point,
                               mem_dump_log_path, func_name, dump_addr)
```

Sources:
- [evaluation/fasttext_embedding_tvm_v07_O3/embedding_tvmO3_decompile.py:89-102]()
- [evaluation/vgg16_tvm_v07_O3/vgg16_tvm_O3_decompile.py:205-330]()
- [evaluation/resnet18_tvm_v07_O3/resnet18_tvm_O3_decompile.py:194-256]()

## Integration with Model Rebuilding

The extracted parameters are saved as JSON files that can be loaded during model rebuilding. The model rebuilding process uses these parameters to create a functionally equivalent PyTorch model.

```mermaid
flowchart LR
    subgraph "Parameter Usage in Model Rebuilding"
        direction TB
        
        json_files["Parameter JSON Files"] --> read_json["Read JSON
        read_json()"]
        
        read_json --> tensor["Convert to PyTorch Tensors"]
        
        tensor --> set_weights["Set Layer Weights
        set_weights()
        set_biases()"]
        
        set_weights --> model["Reconstructed PyTorch Model"]
    end
```

In the model rebuilding scripts, functions like `set_weights` and `set_biases` load parameters from JSON files and set them to the corresponding layers in the PyTorch model:

```python
def set_weights(module: nn.modules, json_path: str):
    w = read_json(json_path)
    module.weight = torch.nn.Parameter(w)

def set_biases(module: nn.modules, json_path: str):
    w = read_json(json_path)
    w = w.reshape(w.shape[1])
    module.bias = torch.nn.Parameter(w)
```

Sources:
- [evaluation/resnet18_tvm_v07_O3/resnet18_tvm_O3_rebuild.py:19-29]()
- [evaluation/vgg16_tvm_v07_O3/vgg16_tvm_O3_rebuild.py:8-27]()
- [evaluation/fasttext_embedding_tvm_v07_O3/embedding_tvmO3_rebuild.py:9-28]()

## Compiler-Specific Considerations

The parameter extraction process may vary slightly depending on the compiler used to generate the DNN binary:

### TVM
For TVM-compiled models, parameters are typically stored in contiguous memory regions and can be accessed directly using their addresses.

### Glow
For Glow-compiled models, parameters might be accessed through a different memory access pattern, requiring special handling during extraction.

Sources:
- [utils.py:100-139]()
- [utils.py:793-906]()

## Summary

Parameter extraction is a critical step in the decompilation of DNN binaries. By leveraging dynamic binary instrumentation via Intel PIN tools, the BTD system can accurately extract model parameters from memory. These parameters, combined with the recovered network topology and layer shapes, enable the reconstruction of functionally equivalent PyTorch models that can be used for further analysis or deployment.

The parameter extraction process involves:
1. Identifying memory addresses of parameters
2. Dumping memory contents using PIN-based tools
3. Converting raw binary data to floating-point values
4. Reshaping parameters according to layer dimensions
5. Storing parameters in JSON files for model rebuilding

This detailed process ensures that the reconstructed model faithfully reproduces the behavior of the original compiled model, with accurate weights and biases for each layer.

---

# Page: Supported Models and Compilers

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

# Page: TVM Support

# TVM Support

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [decompile_eval.sh](decompile_eval.sh)
- [evaluation/fasttext_embedding_tvm_v07_O0/embedding_tvmO0_decompile.py](evaluation/fasttext_embedding_tvm_v07_O0/embedding_tvmO0_decompile.py)
- [evaluation/fasttext_embedding_tvm_v07_O0/embedding_tvmO0_rebuild.py](evaluation/fasttext_embedding_tvm_v07_O0/embedding_tvmO0_rebuild.py)
- [evaluation/fasttext_embedding_tvm_v07_O3/embedding_tvmO3_decompile.py](evaluation/fasttext_embedding_tvm_v07_O3/embedding_tvmO3_decompile.py)
- [evaluation/fasttext_embedding_tvm_v07_O3/embedding_tvmO3_rebuild.py](evaluation/fasttext_embedding_tvm_v07_O3/embedding_tvmO3_rebuild.py)
- [evaluation/resnet18_tvm_v07_O0/resnet18_tvm_O0_decompile.py](evaluation/resnet18_tvm_v07_O0/resnet18_tvm_O0_decompile.py)
- [evaluation/resnet18_tvm_v07_O0/resnet18_tvm_O0_rebuild.py](evaluation/resnet18_tvm_v07_O0/resnet18_tvm_O0_rebuild.py)
- [evaluation/resnet18_tvm_v07_O3/resnet18_tvm_O3_decompile.py](evaluation/resnet18_tvm_v07_O3/resnet18_tvm_O3_decompile.py)
- [evaluation/resnet18_tvm_v07_O3/resnet18_tvm_O3_rebuild.py](evaluation/resnet18_tvm_v07_O3/resnet18_tvm_O3_rebuild.py)
- [evaluation/shufflenet_tvm_v07_O0/shufflenet_tvm_O0_decompile.py](evaluation/shufflenet_tvm_v07_O0/shufflenet_tvm_O0_decompile.py)
- [evaluation/vgg16_tvm_v07_O0/vgg16_tvm_O0_decompile.py](evaluation/vgg16_tvm_v07_O0/vgg16_tvm_O0_decompile.py)
- [evaluation/vgg16_tvm_v07_O0/vgg16_tvm_O0_rebuild.py](evaluation/vgg16_tvm_v07_O0/vgg16_tvm_O0_rebuild.py)
- [evaluation/vgg16_tvm_v07_O3/vgg16_tvm_O3_decompile.py](evaluation/vgg16_tvm_v07_O3/vgg16_tvm_O3_decompile.py)
- [evaluation/vgg16_tvm_v07_O3/vgg16_tvm_O3_rebuild.py](evaluation/vgg16_tvm_v07_O3/vgg16_tvm_O3_rebuild.py)
- [ida/dataset_pre_label.py](ida/dataset_pre_label.py)
- [ida/refine_glow_labels.py](ida/refine_glow_labels.py)

</details>



This page describes BTD's capabilities for decompiling neural network executables that have been compiled by TVM. For information about Glow-compiled networks, see [Glow Support](#5.2).

## Overview

TVM (Tensor Virtual Machine) is a popular deep learning compiler framework used to optimize and deploy neural networks across diverse hardware backends. BTD supports decompiling executables created with multiple versions of TVM (v0.7, v0.8, v0.9.dev) and both unoptimized (O0) and optimized (O3) compilation settings. This diversity of support enables comprehensive recovery of models deployed in different production environments.

The TVM support in BTD allows for:
- Recovery of network topology from TVM-compiled binaries
- Extraction of layer parameters (weights, biases)
- Shape inference for tensors in each layer
- Reconstruction of functionally equivalent PyTorch models

Sources: [decompile_eval.sh:124-199](), [decompile_eval.sh:202-277](), [decompile_eval.sh:279-353]()

## TVM Binary Characteristics

### TVM Compilation Workflow

```mermaid
flowchart LR
    subgraph "TVM Compilation"
        direction TB
        model["Original Model\n(ONNX, PyTorch, etc.)"] --> relay["Relay IR"]
        relay --> lowered["Lowered IR"]
        lowered --> opt["Optimization Passes"]
        opt --> code["Code Generation"]
        code --> binary["Executable Binary"]
    end

    subgraph "BTD Decompilation"
        direction TB
        binary2["TVM-compiled Executable"] --> trace["Dynamic Tracing"]
        trace --> operators["Operator Identification"]
        operators --> params["Parameter Extraction"]
        params --> rebuild["Model Rebuilding"]
        rebuild --> pytorch["Recovered PyTorch Model"]
    end

    binary --> binary2
```

TVM-compiled binaries have distinctive characteristics that BTD leverages for decompilation:

1. **Function Naming Pattern**: TVM functions follow recognizable prefixing patterns:
   - TVM v0.7 O0: `fused_*` (e.g., `fused_nn_conv2d`)
   - TVM v0.8+ O0: `tvmgen_default_fused_*` 
   - Optimized versions have more complex fusion patterns

2. **Memory Layout**: TVM uses consistent memory layouts for tensors, which helps BTD recover tensor shapes

3. **Parameter Storage**: Parameters are stored in a structured format with identifiable access patterns

Sources: [ida/dataset_pre_label.py:32-108](), [evaluation/resnet18_tvm_v07_O0/resnet18_tvm_O0_decompile.py:37-57]()

## Version-Specific Decompilation Strategies

BTD employs different strategies for handling TVM binaries depending on their version and optimization level:

```mermaid
flowchart TD
    binary["TVM Binary"] --> version["Version Detection"]
    
    version --> v07["TVM v0.7"]
    version --> v08["TVM v0.8"]
    version --> v09["TVM v0.9.dev"]
    
    v07 --> opt1["Optimization\nLevel Detection"]
    v08 --> opt2["Optimization\nLevel Detection"]
    v09 --> opt3["Optimization\nLevel Detection"]
    
    opt1 --> o00["O0 Handler"]
    opt1 --> o03["O3 Handler"]
    opt2 --> o01["O0 Handler"]
    opt2 --> o04["O3 Handler"]
    opt3 --> o02["O0 Handler"]
    opt3 --> o05["O3 Handler"]
    
    o00 --> func1["Function Name Pattern:\nfused_*"]
    o03 --> func2["Function Name Pattern:\nfused_*\nComplex Fusion Detection"]
    o01 --> func3["Function Name Pattern:\ntvmgen_default_fused_*"]
    o04 --> func4["Function Name Pattern:\ntvmgen_default_fused_*\nComplex Fusion Detection"]
    o02 --> func5["Function Name Pattern:\ntvmgen_default_fused_*"]
    o05 --> func6["Function Name Pattern:\ntvmgen_default_fused_*\nComplex Fusion Detection"]

    func1 --> decomp["Decompilation Pipeline"]
    func2 --> decomp
    func3 --> decomp
    func4 --> decomp
    func5 --> decomp
    func6 --> decomp
```

The key differences in handling are:

1. **O0 (Unoptimized) vs O3 (Optimized)**: 
   - O0 binaries have simpler operator patterns and easier-to-trace control flow
   - O3 binaries feature complex fused operators requiring additional analysis for separation

2. **Version-Specific Prefixes**:
   - Version 0.7 uses simpler prefix patterns
   - Versions 0.8 and 0.9.dev use more structured prefixes with additional namespacing

Sources: [ida/dataset_pre_label.py:111-164](), [ida/dataset_pre_label.py:165-216](), [evaluation/resnet18_tvm_v07_O0/resnet18_tvm_O0_decompile.py:37-57](), [evaluation/resnet18_tvm_v07_O3/resnet18_tvm_O3_decompile.py:37-57]()

## TVM Decompilation Pipeline

The process for decompiling TVM-compiled neural networks consists of several key stages:

```mermaid
flowchart TD
    subgraph "TVM Decompilation Pipeline"
        direction TB
        binary["TVM Binary"] --> func_trace["Function Trace\nExtraction"]
        func_trace --> layer_seq["Layer Sequence\nIdentification"]
        layer_seq --> topo["Topology Construction"]
        
        binary --> shape_recovery["Shape Recovery"]
        shape_recovery --> conv["Convolutional Layer\nAnalysis"]
        shape_recovery --> dense["Dense Layer\nAnalysis"]
        shape_recovery --> pool["Pooling Layer\nAnalysis"]
        shape_recovery --> other["Other Layer\nAnalysis"]
        
        topo --> param_extract["Parameter Extraction"]
        conv --> param_extract
        dense --> param_extract
        pool --> param_extract
        other --> param_extract
        
        param_extract --> rebuild["Model Rebuilding"]
    end
```

### 1. Layer Sequence Identification

BTD first tracks the execution flow of the TVM binary to identify the sequence of operators:

```python
# Key steps for TVM function tracing
utils.get_funcs_trace(prog_path, in_data, log_path, label_file, compiler='tvm')
utils.print_layer_label_tvm(log_path)
utils.get_funcs_trace(prog_path, in_data, log_path, label_file, compiler='tvm', only_fused=True)
utils.print_layer_label_tvm(log_path, config_path='config.json', only_fused=True)
func_meta_data, topo_list = utils.print_input_id(log_path)
```

This process:
1. Logs function calls during execution
2. Identifies TVM-specific function patterns
3. Associates functions with neural network operations
4. Constructs the computational graph topology

Sources: [evaluation/resnet18_tvm_v07_O0/resnet18_tvm_O0_decompile.py:37-47](), [evaluation/resnet18_tvm_v07_O3/resnet18_tvm_O3_decompile.py:37-46]()

### 2. Shape Recovery

Once the layer sequence is established, BTD recovers tensor shapes through symbolic execution:

```mermaid
flowchart LR
    subgraph "TVM Shape Recovery"
        direction TB
        trace["Function Trace"] --> slice["Trace Filtering"]
        slice --> symex["Symbolic Execution"]
        symex --> analysis["Memory Access Analysis"]
        analysis --> shapes["Tensor Shapes"]
    end
```

Key shape recovery techniques for TVM binaries:

1. **Trace Filtering**: Identifies code regions that compute or use tensor dimensions
2. **Symbolic Execution**: Tracks variable values and memory accesses symbolically
3. **Loop Structure Analysis**: Extracts loop bounds which correspond to tensor dimensions
4. **Memory Access Patterns**: Analyzes how tensors are accessed to infer dimensions

For optimized (O3) TVM binaries, additional techniques are required:
- Special handling of fused operators
- Analysis of complex memory layouts (e.g., for NCHWc format)

Sources: [evaluation/resnet18_tvm_v07_O0/resnet18_tvm_O0_decompile.py:62-148](), [evaluation/resnet18_tvm_v07_O3/resnet18_tvm_O3_decompile.py:54-149]()

### 3. Parameter Extraction

After identifying layer shapes, BTD extracts the parameters (weights, biases):

```python
# Extraction of parameters for TVM-compiled models
utils.extract_params_tvm(prog_path, in_data, w_shape, dump_point, 
                        mem_dump_log_path, func_name, func_type, data_index)
```

This process:
1. Identifies memory regions containing parameters
2. Captures parameter values during execution
3. Reshapes extracted data according to recovered tensor shapes
4. Maps parameters to their corresponding layers

Special handling is required for different types of layers:
- Convolutional layers: Extract filters, biases
- BatchNorm layers: Extract mean, variance, gamma, beta
- Dense layers: Extract weight matrices and biases

Sources: [evaluation/resnet18_tvm_v07_O0/resnet18_tvm_O0_decompile.py:182-286](), [evaluation/resnet18_tvm_v07_O3/resnet18_tvm_O3_decompile.py:197-316]()

## TVM Operator Recognition

BTD identifies TVM operators through a combination of techniques:

```mermaid
flowchart LR
    subgraph "TVM Operator Identification"
        direction TB
        func["Function Name"] --> prefix["Prefix Analysis"]
        prefix --> op_type["Base Operator Type"]
        
        func --> params["Function Parameters"]
        params --> sig["Signature Analysis"]
        
        func --> body["Function Body"]
        body --> pat["Instruction Pattern"]
        
        op_type --> final["Identified Operator"]
        sig --> final
        pat --> final
    end
```

### TVM Function Name Patterns

For unoptimized (O0) TVM binaries, operator identification is relatively straightforward:

| TVM Version | Function Name Pattern | Example |
|-------------|------------------------|---------|
| v0.7 | `fused_operator_name` | `fused_nn_conv2d` |
| v0.8+ | `tvmgen_default_fused_operator_name` | `tvmgen_default_fused_nn_conv2d` |

For optimized (O3) TVM binaries, function names can be more complex due to operator fusion:

| Pattern | Example | Meaning |
|---------|---------|---------|
| `fused_operator1_operator2` | `fused_conv2d_add_relu` | Conv2D followed by Add and ReLU |
| `fused_multiply_add_add_relu` | | Multiple operations fused together |
| `fused_conv2d_multiply_add` | | Conv2D with scaling and addition |

BTD parses these naming patterns to identify the operators present in the binary.

Sources: [ida/dataset_pre_label.py:32-108](), [ida/refine_glow_labels.py:150-187]()

## Supported Models and TVM Versions

BTD supports decompiling a variety of models compiled with different TVM versions:

| Model | v0.7 O0 | v0.7 O3 | v0.8 O0 | v0.8 O3 | v0.9.dev O0 | v0.9.dev O3 |
|-------|---------|---------|---------|---------|-------------|-------------|
| ResNet18 | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ |
| VGG16 | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ |
| MobileNet | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ |
| EfficientNet | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ |
| InceptionV1 | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ |
| ShuffleNet | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ |
| FastText Embedding | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ |

Sources: [decompile_eval.sh:124-353]()

## Rebuilding TVM Models

After decompilation, BTD rebuilds functionally equivalent PyTorch models from the extracted information:

```mermaid
flowchart TD
    subgraph "TVM Model Rebuilding"
        direction LR
        topo["Topology (topo_list.json)"] --> struct["Model Structure"]
        meta["Metadata (meta_data.json)"] --> struct
        params["Parameters (*.json)"] --> weights["Layer Weights/Biases"]
        
        struct --> pymodel["PyTorch Model Creation"]
        weights --> pymodel
        
        pymodel --> forward["Forward Graph Construction"]
        forward --> rebuilt["Rebuilt PyTorch Model"]
    end
```

Key steps in the rebuilding process:

1. **Model Structure Creation**: Create PyTorch modules according to the recovered topology
2. **Parameter Loading**: Load extracted weights and biases into the PyTorch modules
3. **Forward Graph Construction**: Implement the forward pass according to the recovered computational graph

Example of rebuilding a TVM-compiled model in PyTorch:

```python
# Creating PyTorch layers
net.append(nn.Conv2d(in_channels=3, out_channels=64, kernel_size=7, stride=2, padding=3))
set_weights(net[-1], './0028.weights_0.json')

net.append(nn.BatchNorm2d(num_features=64, affine=False, track_running_stats=False))
set_bn_weights(net[-1], './0176.gamma_0.json')
set_biases(net[-1], './0077.beta_0.json')
set_var(net[-1], './0117.var_0.json')
set_mean(net[-1], './0162.mean_0.json')
```

The system handles differently:
- TVM v0.7 O0: Simpler reconstruction
- TVM v0.7 O3: More complex handling of fused operators
- TVM v0.8+ O0/O3: Additional processing for newer memory layout schemes

Sources: [evaluation/resnet18_tvm_v07_O0/resnet18_tvm_O0_rebuild.py:55-272](), [evaluation/resnet18_tvm_v07_O3/resnet18_tvm_O3_rebuild.py:55-198]()

## Special Cases in TVM Support

### BatchNorm Reconstruction

TVM often compiles BatchNorm layers into a sequence of elemental operations:
```
[add, sqrt, divide, multiply, expand_dims, multiply, negative, multiply, add, expand_dims, add]
```

BTD includes special detection logic to recognize and merge these operations back into a single BatchNorm layer during decompilation.

### Handling Embedded Models

For embedding models like FastText, BTD uses specialized extraction techniques:

```python
# For embedding models
embedding_start = int('0x4190c0', 16)
for param in param_list:
    if param > embedding_start:
        dict_size = (param - embedding_start)/4/shape
        dict_size = math.floor(dict_size)
        print('embedding dict size: {}'.format(dict_size))
        break
```

This enables accurate recovery of embedding dictionaries and their dimensions.

Sources: [evaluation/fasttext_embedding_tvm_v07_O0/embedding_tvmO0_decompile.py:50-81](), [evaluation/fasttext_embedding_tvm_v07_O3/embedding_tvmO3_decompile.py:50-81]()

## Challenges and Limitations

While BTD provides robust TVM support, some challenges remain:

1. **Complex Operator Fusion**: Highly optimized TVM binaries may contain custom fusion patterns requiring specialized analysis
2. **Custom Operators**: User-defined TVM operators may require additional identification logic
3. **Memory Layout Optimizations**: Advanced memory layout optimizations in newer TVM versions may complicate parameter extraction
4. **Version Differences**: Significant architectural changes between TVM versions require version-specific handling

Sources: [evaluation/resnet18_tvm_v07_O3/resnet18_tvm_O3_decompile.py:197-217](), [ida/dataset_pre_label.py:32-108]()

---

# Page: Glow Support

# Glow Support

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [decompile_eval.sh](decompile_eval.sh)
- [evaluation/fasttext_embedding_tvm_v07_O0/embedding_tvmO0_decompile.py](evaluation/fasttext_embedding_tvm_v07_O0/embedding_tvmO0_decompile.py)
- [evaluation/fasttext_embedding_tvm_v07_O0/embedding_tvmO0_rebuild.py](evaluation/fasttext_embedding_tvm_v07_O0/embedding_tvmO0_rebuild.py)
- [evaluation/resnet18_tvm_v07_O0/resnet18_tvm_O0_decompile.py](evaluation/resnet18_tvm_v07_O0/resnet18_tvm_O0_decompile.py)
- [evaluation/resnet18_tvm_v07_O0/resnet18_tvm_O0_rebuild.py](evaluation/resnet18_tvm_v07_O0/resnet18_tvm_O0_rebuild.py)
- [evaluation/shufflenet_tvm_v07_O0/shufflenet_tvm_O0_decompile.py](evaluation/shufflenet_tvm_v07_O0/shufflenet_tvm_O0_decompile.py)
- [evaluation/vgg16_tvm_v07_O0/vgg16_tvm_O0_decompile.py](evaluation/vgg16_tvm_v07_O0/vgg16_tvm_O0_decompile.py)
- [evaluation/vgg16_tvm_v07_O0/vgg16_tvm_O0_rebuild.py](evaluation/vgg16_tvm_v07_O0/vgg16_tvm_O0_rebuild.py)
- [ida/dataset_pre_label.py](ida/dataset_pre_label.py)
- [ida/refine_glow_labels.py](ida/refine_glow_labels.py)
- [statistic.py](statistic.py)

</details>



This page documents the BTD system's capabilities for decompiling neural network models compiled with the Glow compiler. For information about TVM-compiled networks, see [TVM Support](#5.1).

## Introduction

Glow (Graph Lowering) is a machine learning compiler developed by Facebook (now Meta) that optimizes neural networks for various hardware targets. It transforms models from high-level frameworks like PyTorch into efficient executables. The BTD system supports decompiling neural networks compiled with Glow, allowing users to recover the original model architecture, parameters, and computational graph from these binaries.

## Supported Glow Versions and Models

The BTD system supports decompiling neural networks compiled with multiple versions of Glow:

| Glow Version | Year | Supported |
|--------------|------|-----------|
| Glow 2020    | 2020 | Yes       |
| Glow 2021    | 2021 | Yes       |
| Glow 2022    | 2022 | Yes       |

BTD can decompile a wide range of model architectures compiled with Glow:

| Model Architecture | Support Status |
|-------------------|----------------|
| VGG16             | Full support   |
| ResNet18          | Full support   |
| MobileNet         | Full support   |
| EfficientNet      | Full support   |
| InceptionV1       | Full support   |
| ShuffleNetV2      | Full support   |
| FastText Embedding| Full support   |

Sources: [decompile_eval.sh:9-121](), [statistic.py:108-149]()

## Glow Decompilation Architecture

The BTD system uses a specialized pipeline for decompiling Glow-compiled neural networks:

```mermaid
graph TD
    subgraph "Glow Support in BTD"
        GlowBinary["Glow-compiled Binary"] --> FunctionExtraction["Function Extraction"]
        FunctionExtraction --> FunctionLabeling["Function Labeling"]
        FunctionLabeling --> ExecutionTracing["Execution Tracing"]
        ExecutionTracing --> TraceFiltering["Trace Filtering"]
        TraceFiltering --> OperatorIdent["Operator Identification"]
        OperatorIdent --> ShapeRecovery["Shape Recovery"]
        ShapeRecovery --> ParamExtraction["Parameter Extraction"]
        ParamExtraction --> ModelRebuilding["Model Rebuilding"]
        ModelRebuilding --> Evaluation["Evaluation"]
    end
```

The decompilation process follows these major steps:
1. Extract operator functions from the Glow-compiled binary
2. Label the functions based on Glow-specific naming patterns
3. Generate execution traces by running the binary with test inputs
4. Filter the traces to identify relevant operations
5. Identify neural network operators from the functions
6. Recover tensor shapes through memory access analysis
7. Extract model parameters from memory
8. Rebuild the model using the recovered information
9. Evaluate the rebuilt model against the original binary

Sources: [decompile_eval.sh:9-46](), [decompile_eval.sh:362-416]()

## Glow-specific Challenges and Solutions

Decompiling Glow-compiled binaries presents several unique challenges:

### Operator Naming Conventions

Glow uses specific naming patterns for operators, making them easier to identify than in other compilers:

```mermaid
graph TD
    subgraph "main_GLOW function in dataset_pre_label.py"
        GlowBinary["Glow-compiled Binary"] --> ExtractNames["Extract Function Names"]
        ExtractNames --> FilterLibjit["Filter Functions with 'libjit' (line 241)"]
        FilterLibjit --> ParseType["Parse Operator Type: label = label.replace('libjit_', '') (line 242)"]
        ParseType --> HandleDigits["Remove Digits: label = label[:label.rfind('_')] (line 244)"]
        HandleDigits --> HandleF["Remove _f: label = label[:-2] (line 246)"]
        HandleF --> RefineWithIR["Refine Labels with IR using refine_labels"]
        RefineWithIR --> IdentifiedOps["Identified Operators (labels_set)"]
    end
```

BTD identifies Glow operators by:
1. Extracting function names from the binary
2. Filtering for functions with "libjit" in their name
3. Removing the "libjit_" prefix to get the operator type
4. Handling special cases like numeric suffixes and "_f" suffixes
5. Refining labels using Glow's Intermediate Representation (IR)

Sources: [ida/dataset_pre_label.py:220-253](), [ida/refine_glow_labels.py:53-76]()

### Stacked Kernels and IR Analysis

Glow often merges multiple operations into "stacked kernels" for optimization. BTD handles this by:

1. Identifying stacked kernels in the binary
2. Extracting the IR representation of the operations
3. Matching function calls with IR operations
4. Refining the operator identification based on this matching

The `refine_glow_labels.py` script specifically handles cases where multiple operations are merged:

```
merge_stacked_kernels(op_list):
  # Identifies sequences like 'element, element, relu' and merges them
  # Returns a more accurate operation list
```

Sources: [ida/refine_glow_labels.py:36-50](), [ida/refine_glow_labels.py:129-145]()

## Parameter Extraction Process

Extracting parameters from Glow-compiled binaries requires specialized techniques:

```mermaid
graph TD
    subgraph "extract_params_tvm in utils.py"
        GlowBinary["Glow-compiled Binary"] --> RunBinary["Run Binary with PIN: utils.generate_inst_trace"]
        RunBinary --> TraceExec["Trace Execution: trace_filter.get_trace"]
        TraceExec --> SymbolicExec["Symbolic Execution: utils.generate_symbolic_expression"]
        SymbolicExec --> RecoverShape["Recover Shape: utils.recover_shape_tvm"]
        RecoverShape --> ExtractParams["Extract Parameters: utils.extract_params_tvm"]
        ExtractParams --> WriteJSON["Write to JSON: list_to_json, dict_to_json"]
        WriteJSON --> RebuildModel["Rebuild Model: *_rebuild.py scripts"]
    end
```

BTD extracts parameters through:
1. Running the Glow binary with Intel PIN for instrumentation
2. Collecting and filtering execution traces
3. Performing symbolic execution on relevant functions
4. Analyzing memory access patterns to recover shapes
5. Extracting parameter values from memory during execution
6. Converting parameters to the appropriate format for model rebuilding

For Glow specifically, BTD leverages the consistency in how parameters are stored and accessed, which simplifies the extraction process compared to some other compilers.

Sources: [decompile_eval.sh:9-46](), [evaluation/shufflenet_tvm_v07_O0/shufflenet_tvm_O0_decompile.py:177-201]()

## Glow Decompilation Workflow

The complete decompilation workflow for Glow-compiled models follows this sequence:

```mermaid
sequenceDiagram
    participant Binary as "Glow-compiled Binary"
    participant BTD as "BTD System"
    participant Model as "Rebuilt Model"
    
    Binary->>BTD: Extract Functions
    BTD->>BTD: Label Functions
    Binary->>BTD: Generate Execution Traces
    BTD->>BTD: Filter Traces
    BTD->>BTD: Identify Operators
    BTD->>BTD: Recover Tensor Shapes
    Binary->>BTD: Extract Parameters
    BTD->>Model: Rebuild Model
    Model->>Binary: Compare Outputs
```

This process is orchestrated through model-specific decompilation scripts that follow a consistent pattern:

1. Set up paths and parameters
2. Trace function calls by running the binary
3. Extract operator types and build a computational graph
4. Recover shapes through symbolic execution and trace analysis
5. Extract parameters and save them as JSON files
6. Rebuild the model using the extracted information

Sources: [decompile_eval.sh:9-46](), [decompile_eval.sh:362-416]()

## Model Rebuilding and Evaluation

After extracting all necessary information, BTD rebuilds the model using PyTorch:

1. The system creates a model architecture matching the computational graph
2. Initializes layers with the correct shapes
3. Loads extracted parameters into the corresponding layers
4. Runs the model on the same inputs as the original binary
5. Compares outputs to verify correctness

The evaluation process compares the outputs of the original Glow binary and the rebuilt model:

```
# From decompile_eval.sh (example for VGG16 Glow 2020)
echo " - Rebuilt model output:"
python3 ./vgg16_glow_rebuild.py /home/cat.bin
echo " - DNN Executable output:"
$DATA_DIR/Glow-2020/vgg16_glow/vgg16_strip.out /home/cat.bin
```

This validation ensures that the decompiled model accurately reproduces the behavior of the original compiled model.

Sources: [decompile_eval.sh:362-416](), [evaluation/vgg16_tvm_v07_O0/vgg16_tvm_O0_rebuild.py:30-136](), [evaluation/resnet18_tvm_v07_O0/resnet18_tvm_O0_rebuild.py:55-296]()

## Comparison with Other Compilers

Decompiling Glow-compiled binaries has some advantages compared to other compilers like TVM:

| Aspect | Glow | TVM |
|--------|------|-----|
| Operator Identification | Easier due to consistent naming patterns (libjit_*) | Requires more complex pattern matching |
| Function Structure | More standardized implementation of operators | Varies with optimization level |
| IR Availability | Can analyze Glow IR to assist decompilation | Less IR information directly available |
| Parameters Storage | More consistent memory layout | Varies with optimization level |

The statistics module in BTD collects data about Glow-compiled binaries to better understand their characteristics:

```python
# From statistic.py
func_count, asm_count = scan(os.path.join(data_dir, "Glow-2020/vgg16_glow/vgg16_glow_ida"), func_count, asm_count)
func_count, asm_count = scan(os.path.join(data_dir, "Glow-2021/vgg16_glow/vgg16_funcs"), func_count, asm_count)
func_count, asm_count = scan(os.path.join(data_dir, "Glow-2022/vgg16_glow/vgg16_funcs"), func_count, asm_count)
print("Glow VGG16:\nAvg. #Func {}, Avg. #Asm Inst {}\n".format(func_count/3, asm_count/3))
```

This analysis helps BTD adapt to differences between compiler versions and optimize the decompilation process.

Sources: [statistic.py:108-149](), [ida/dataset_pre_label.py:220-253]()

## Conclusion

BTD's support for Glow-compiled neural networks provides a robust solution for recovering model information from binaries. The system leverages Glow's specific characteristics, such as naming conventions and memory layout, to accurately identify operators, recover shapes, extract parameters, and rebuild functional models.

The decompilation process has been validated across multiple model architectures and Glow versions, demonstrating the system's ability to handle a wide range of compiled neural networks.

Sources: [decompile_eval.sh:9-121](), [decompile_eval.sh:362-536]()