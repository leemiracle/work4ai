<!-- source: DeepWiki mcp.deepwiki.com · repo monkbai/DNN-decompiler · page 1 Home · fetched 2026-11-16 -->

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

