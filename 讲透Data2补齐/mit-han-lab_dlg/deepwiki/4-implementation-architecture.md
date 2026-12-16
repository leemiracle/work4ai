<!-- source: DeepWiki mcp.deepwiki.com · repo mit-han-lab/dlg · page 4 Implementation Architecture · fetched 2026-11-22 -->

# Implementation Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [main.py](main.py)
- [models/vision.py](models/vision.py)
- [utils.py](utils.py)

</details>



This document provides a comprehensive technical overview of the Deep Leakage from Gradients codebase structure, detailing the major components, their interactions, and the execution flow of the gradient matching attack. This page focuses on the high-level architecture and component organization. For detailed walkthroughs of specific subsystems, see [Main Script Walkthrough](#4.1), [Neural Network Models](#4.2), and [Utility Functions](#4.3). For API specifications, refer to [API Reference](#5).

## Scope

This architecture documentation covers:
- Overall codebase structure and module organization
- Component responsibilities and interfaces
- Data flow between major system components
- Execution sequence from initialization to reconstruction
- Dependency relationships between modules

## Codebase Structure Overview

The implementation consists of three primary modules organized in a flat structure:

| Module | Path | Primary Responsibility | Lines of Code |
|--------|------|------------------------|---------------|
| Main Orchestrator | `main.py` | Entry point, attack execution, visualization | 106 |
| Model Architectures | `models/vision.py` | Neural network definitions (LeNet, ResNet family) | 159 |
| Utilities | `utils.py` | Label encoding and loss computation | 13 |

**Sources:** [main.py:1-106](), [models/vision.py:1-159](), [utils.py:1-13]()

## High-Level Component Architecture

```mermaid
graph TB
    subgraph "Entry Point"
        CLI["argparse CLI<br/>(--index, --image)"]
    end
    
    subgraph "main.py Orchestration"
        INIT["Initialization<br/>Device setup, CIFAR-100 loading<br/>(lines 26-33)"]
        GTLOAD["Ground Truth Loading<br/>Data and label preparation<br/>(lines 35-46)"]
        MODEL["Model Instantiation<br/>LeNet with weights_init<br/>(lines 50-56)"]
        GTGRAD["Ground Truth Gradient<br/>Computation & Storage<br/>(lines 59-64)"]
        DUMMYINIT["Dummy Data Initialization<br/>Random noise tensors<br/>(lines 67-68)"]
        OPTLOOP["LBFGS Optimization Loop<br/>300 iterations with closure<br/>(lines 72-96)"]
        VIS["Visualization Generation<br/>matplotlib output<br/>(lines 98-105)"]
    end
    
    subgraph "models/vision.py"
        LENET["LeNet Class<br/>3-layer CNN + FC<br/>(lines 15-36)"]
        WEIGHTSINIT["weights_init Function<br/>Uniform initialization<br/>(lines 9-13)"]
        RESNET["ResNet Family<br/>BasicBlock, Bottleneck, ResNet<br/>(lines 58-157)"]
    end
    
    subgraph "utils.py"
        L2O["label_to_onehot<br/>One-hot encoding<br/>(lines 5-9)"]
        CELOSS["cross_entropy_for_onehot<br/>Loss computation<br/>(lines 11-12)"]
    end
    
    CLI --> INIT
    INIT --> GTLOAD
    GTLOAD --> MODEL
    GTLOAD --> L2O
    MODEL --> LENET
    MODEL --> WEIGHTSINIT
    GTGRAD --> LENET
    GTGRAD --> CELOSS
    OPTLOOP --> LENET
    OPTLOOP --> CELOSS
    
    GTLOAD --> GTGRAD
    MODEL --> GTGRAD
    GTGRAD --> DUMMYINIT
    DUMMYINIT --> OPTLOOP
    OPTLOOP --> VIS
```

**Diagram: Component Interaction Map**

This diagram illustrates the flow of control through the major components. The `main.py` orchestrator coordinates all operations, invoking `LeNet` from `models/vision.py` for forward passes and gradient computation, and using `label_to_onehot` and `cross_entropy_for_onehot` from `utils.py` for data preprocessing and loss calculation.

**Sources:** [main.py:1-106](), [models/vision.py:1-159](), [utils.py:1-13]()

## Core Component Responsibilities

### Main Orchestrator (`main.py`)

The main script serves as the single entry point and orchestrates the entire attack workflow. Key responsibilities include:

| Function | Lines | Description |
|----------|-------|-------------|
| Argument parsing | 19-24 | Processes `--index` (CIFAR-100 index) and `--image` (custom path) arguments |
| Device configuration | 26-29 | Auto-detects CUDA availability and sets execution device |
| Dataset loading | 31-33 | Loads CIFAR-100 dataset with torchvision |
| Ground truth preparation | 35-46 | Loads and transforms target image and label |
| Model setup | 50-56 | Instantiates `LeNet` and applies `weights_init` |
| Original gradient computation | 59-64 | Computes and stores gradients from ground truth data |
| Dummy initialization | 67-68 | Creates random tensors for data and label |
| Optimization execution | 72-96 | Runs LBFGS optimizer for 300 iterations |
| Visualization | 98-105 | Generates comparison plots using matplotlib |

**Sources:** [main.py:1-106]()

### Model Architecture Module (`models/vision.py`)

Provides neural network implementations used as the shared model in the attack:

| Component | Lines | Purpose |
|-----------|-------|---------|
| `weights_init` | 9-13, 52-56 | Uniform weight initialization function [-0.5, 0.5] |
| `LeNet` class | 15-36 | Primary attack model: 3 Conv layers + 1 FC layer |
| `BasicBlock` | 58-80 | ResNet building block with expansion=1 |
| `Bottleneck` | 83-108 | ResNet building block with expansion=4 |
| `ResNet` class | 111-141 | Generic ResNet architecture |
| Factory functions | 144-157 | `ResNet18()`, `ResNet34()`, `ResNet50()`, `ResNet101()`, `ResNet152()` |

**Note:** The demonstration uses `LeNet` exclusively. ResNet architectures are available but not invoked in the main script.

**Sources:** [models/vision.py:1-159]()

### Utility Module (`utils.py`)

Provides two essential helper functions:

| Function | Lines | Signature | Purpose |
|----------|-------|-----------|---------|
| `label_to_onehot` | 5-9 | `(target, num_classes=100)` | Converts integer labels to one-hot encoded tensors |
| `cross_entropy_for_onehot` | 11-12 | `(pred, target)` | Computes cross-entropy loss for one-hot targets |

These utilities are critical because the gradient matching algorithm operates on one-hot encoded labels rather than integer class indices, enabling gradient-based optimization of the label space.

**Sources:** [utils.py:1-13]()

## Data Flow Architecture

```mermaid
graph LR
    subgraph "Input Sources"
        CIFAR["CIFAR-100 Dataset<br/>dst variable"]
        CUSTOM["Custom Image<br/>PIL.Image.open"]
        ARGS["Command Line Args<br/>args.index, args.image"]
    end
    
    subgraph "Data Transformation Pipeline"
        TP["transforms.ToTensor<br/>tp variable<br/>(line 32)"]
        VIEW["tensor.view reshape<br/>(lines 43, 45)"]
        L2OH["label_to_onehot<br/>(line 46)"]
    end
    
    subgraph "Model Forward Pass"
        LENETFWD["net forward<br/>LeNet(gt_data)<br/>(line 60)"]
        LENETDUMMY["net forward<br/>LeNet(dummy_data)<br/>(line 80)"]
    end
    
    subgraph "Gradient Computation"
        GTGRAD["torch.autograd.grad<br/>original_dy_dx<br/>(lines 62-64)"]
        DUMMYGRAD["torch.autograd.grad<br/>dummy_dy_dx<br/>(line 83)"]
    end
    
    subgraph "Optimization"
        GRADDIFF["grad_diff calculation<br/>L2 distance<br/>(lines 85-87)"]
        LBFGS["optimizer.step<br/>LBFGS updates<br/>(line 92)"]
    end
    
    subgraph "Output"
        HISTORY["history list<br/>Intermediate snapshots<br/>(line 96)"]
        PLOT["matplotlib visualization<br/>(lines 98-105)"]
    end
    
    ARGS --> CIFAR
    ARGS --> CUSTOM
    CIFAR --> TP
    CUSTOM --> TP
    TP --> VIEW
    VIEW --> L2OH
    VIEW --> LENETFWD
    L2OH --> LENETFWD
    LENETFWD --> GTGRAD
    
    GTGRAD --> GRADDIFF
    VIEW --> LENETDUMMY
    LENETDUMMY --> DUMMYGRAD
    DUMMYGRAD --> GRADDIFF
    GRADDIFF --> LBFGS
    LBFGS --> HISTORY
    HISTORY --> PLOT
```

**Diagram: End-to-End Data Flow**

This diagram traces data from input sources through transformation, model processing, gradient computation, optimization, and final visualization. The dual paths (ground truth and dummy) converge at the `grad_diff` calculation, which drives the LBFGS optimizer.

**Sources:** [main.py:26-105]()

## Execution Sequence

```mermaid
sequenceDiagram
    participant User
    participant argparse
    participant Dataset as "datasets.CIFAR100"
    participant Transform as "transforms.ToTensor"
    participant Utils as "utils module"
    participant Net as "LeNet instance"
    participant Autograd as "torch.autograd.grad"
    participant Optimizer as "LBFGS optimizer"
    participant Plot as "matplotlib.pyplot"
    
    User->>argparse: "python main.py --index 25"
    argparse-->>User: "args object"
    
    Note over Dataset: "Line 31: dst = datasets.CIFAR100"
    Dataset-->>Transform: "dst[25][0] PIL Image"
    Transform-->>Utils: "gt_data tensor [1,3,32,32]"
    
    Note over Utils: "Line 46: label_to_onehot"
    Utils-->>Net: "gt_onehot_label [1,100]"
    
    Note over Net: "Line 56: net.apply(weights_init)"
    Note over Net: "Line 60: pred = net(gt_data)"
    Net-->>Autograd: "predictions tensor"
    
    Note over Autograd: "Lines 61-62: criterion & grad"
    Autograd-->>Autograd: "Store original_dy_dx"
    
    Note over Optimizer: "Line 67-68: Initialize dummy tensors"
    Note over Optimizer: "Line 72: optimizer = LBFGS"
    
    loop "300 iterations (lines 76-96)"
        Optimizer->>Net: "Forward dummy_data"
        Net-->>Optimizer: "dummy_pred"
        Optimizer->>Autograd: "Compute dummy_dy_dx"
        Autograd-->>Optimizer: "dummy gradients"
        Optimizer->>Optimizer: "Calculate grad_diff = sum((dummy_grad - original_grad)^2)"
        Optimizer->>Optimizer: "LBFGS step updates dummy_data & dummy_label"
        
        alt "Every 10 iterations"
            Optimizer->>Plot: "Append to history"
        end
    end
    
    Optimizer-->>Plot: "Final reconstruction"
    Plot->>User: "Display comparison figure"
```

**Diagram: Execution Sequence**

This sequence diagram shows the temporal flow of execution from command-line invocation through initialization, gradient computation, iterative optimization, and final visualization. The loop represents the 300 LBFGS iterations that progressively refine `dummy_data` to match `gt_data` by minimizing gradient differences.

**Sources:** [main.py:19-105]()

## Module Dependency Graph

```mermaid
graph TB
    subgraph "Standard Library"
        ARGPARSE["argparse"]
        PPRINT["pprint"]
    end
    
    subgraph "Third-Party Dependencies"
        PIL["PIL.Image"]
        MPL["matplotlib.pyplot"]
        TORCH["torch<br/>torch.nn<br/>torch.nn.functional<br/>torch.autograd"]
        TORCHVISION["torchvision<br/>models, datasets, transforms"]
        NUMPY["numpy"]
    end
    
    subgraph "Project Modules"
        MAIN["main.py"]
        MODELS["models/vision.py"]
        UTILS["utils.py"]
    end
    
    MAIN --> ARGPARSE
    MAIN --> NUMPY
    MAIN --> PPRINT
    MAIN --> PIL
    MAIN --> MPL
    MAIN --> TORCH
    MAIN --> TORCHVISION
    MAIN --> MODELS
    MAIN --> UTILS
    
    MODELS --> TORCH
    MODELS --> TORCHVISION
    
    UTILS --> TORCH
```

**Diagram: Dependency Structure**

This graph shows the import dependencies between modules. The `main.py` script has the most dependencies, importing both external libraries and internal project modules. The `models/vision.py` and `utils.py` modules have minimal dependencies, only requiring core PyTorch functionality.

**Sources:** [main.py:1-17](), [models/vision.py:1-6](), [utils.py:1-2]()

## Key Code Entities and Their Relationships

The following table maps high-level concepts to specific code entities:

| Concept | Code Entity | Location | Type |
|---------|-------------|----------|------|
| Attack orchestrator | `main.py` script execution | main.py | Module |
| Target data | `gt_data` variable | main.py:36, 39 | torch.Tensor |
| Target label | `gt_label`, `gt_onehot_label` | main.py:44, 46 | torch.Tensor |
| Shared model | `net` variable, `LeNet` class | main.py:51, models/vision.py:15-36 | nn.Module |
| Original gradients | `original_dy_dx` list | main.py:64 | List[torch.Tensor] |
| Reconstructed data | `dummy_data` variable | main.py:67 | torch.Tensor |
| Reconstructed label | `dummy_label` variable | main.py:68 | torch.Tensor |
| Gradient matching objective | `grad_diff` calculation | main.py:85-87 | torch.Tensor (scalar) |
| Optimization algorithm | `optimizer` variable, LBFGS | main.py:72 | torch.optim.LBFGS |
| Closure function | `closure()` | main.py:77-90 | Function |
| Loss computation | `criterion`, `cross_entropy_for_onehot` | main.py:57, utils.py:11-12 | Function |
| Label encoding | `label_to_onehot` | utils.py:5-9 | Function |
| Weight initialization | `weights_init` | models/vision.py:9-13 | Function |

**Sources:** [main.py:1-106](), [models/vision.py:1-159](), [utils.py:1-13]()

## Optimization Loop Architecture

The heart of the attack is the optimization loop at [main.py:76-96](). The following diagram details its internal structure:

```mermaid
graph TB
    LOOP["for iters in range 300<br/>(line 76)"]
    
    subgraph "Closure Function (lines 77-90)"
        ZEROGRADS["optimizer.zero_grad<br/>(line 78)"]
        DUMMYFWD["dummy_pred = net dummy_data<br/>(line 80)"]
        SOFTMAX["dummy_onehot_label = softmax dummy_label<br/>(line 81)"]
        DUMMYLOSS["dummy_loss = criterion<br/>(line 82)"]
        DUMMYGRAD["dummy_dy_dx = autograd.grad<br/>create_graph=True<br/>(line 83)"]
        COMPARE["grad_diff = sum (gx - gy)^2<br/>(lines 85-87)"]
        BACKWARD["grad_diff.backward<br/>(line 88)"]
        RETURN["return grad_diff<br/>(line 90)"]
    end
    
    STEP["optimizer.step closure<br/>(line 92)"]
    CHECKPOINT{"iters % 10 == 0?<br/>(line 93)"}
    SAVE["history.append<br/>(line 96)"]
    PRINT["print loss<br/>(line 95)"]
    
    LOOP --> ZEROGRADS
    ZEROGRADS --> DUMMYFWD
    DUMMYFWD --> SOFTMAX
    SOFTMAX --> DUMMYLOSS
    DUMMYLOSS --> DUMMYGRAD
    DUMMYGRAD --> COMPARE
    COMPARE --> BACKWARD
    BACKWARD --> RETURN
    RETURN --> STEP
    STEP --> CHECKPOINT
    CHECKPOINT -->|Yes| PRINT
    CHECKPOINT -->|Yes| SAVE
    CHECKPOINT -->|No| LOOP
    PRINT --> LOOP
    SAVE --> LOOP
```

**Diagram: Optimization Loop Internal Structure**

The closure function is called multiple times per iteration by LBFGS. It performs a forward pass with current `dummy_data`, computes gradients, calculates the L2 distance to `original_dy_dx`, and backpropagates to compute gradients of the loss with respect to `dummy_data` and `dummy_label`. The optimizer then updates these tensors to minimize `grad_diff`.

**Sources:** [main.py:76-96]()

## Model Forward Pass Data Transformation

The `LeNet` architecture transforms input data through multiple stages:

```mermaid
graph LR
    INPUT["Input Tensor<br/>[1, 3, 32, 32]<br/>RGB image"]
    
    CONV1["Conv2d 3→12<br/>kernel=5, stride=2<br/>padding=2<br/>(line 20)"]
    ACT1["Sigmoid<br/>(line 21)"]
    
    CONV2["Conv2d 12→12<br/>kernel=5, stride=2<br/>padding=2<br/>(line 22)"]
    ACT2["Sigmoid<br/>(line 23)"]
    
    CONV3["Conv2d 12→12<br/>kernel=5, stride=1<br/>padding=2<br/>(line 24)"]
    ACT3["Sigmoid<br/>(line 25)"]
    
    FLATTEN["view -1, 768<br/>(line 33)"]
    
    FC["Linear 768→100<br/>(line 28)"]
    
    OUTPUT["Output Tensor<br/>[1, 100]<br/>Class logits"]
    
    INPUT --> CONV1
    CONV1 --> ACT1
    ACT1 --> CONV2
    CONV2 --> ACT2
    ACT2 --> CONV3
    CONV3 --> ACT3
    ACT3 --> FLATTEN
    FLATTEN --> FC
    FC --> OUTPUT
```

**Diagram: LeNet Forward Pass Data Shape Transformation**

Each layer in `LeNet` transforms the data tensor's shape and semantic content. The convolutional layers extract hierarchical features while downsampling spatial dimensions, and the final linear layer maps to 100-class logits (matching CIFAR-100's class count).

**Sources:** [models/vision.py:15-36]()

## Critical Execution Paths

### Ground Truth Gradient Computation Path

```mermaid
graph LR
    GT["gt_data<br/>gt_onehot_label"]
    FWD1["net gt_data"]
    PRED["pred tensor"]
    LOSS["criterion pred, gt_onehot_label"]
    Y["y scalar loss"]
    GRAD["torch.autograd.grad y, net.parameters"]
    STORE["original_dy_dx list"]
    
    GT --> FWD1
    FWD1 --> PRED
    PRED --> LOSS
    GT --> LOSS
    LOSS --> Y
    Y --> GRAD
    GRAD --> STORE
```

**Sources:** [main.py:59-64]()

### Dummy Gradient Computation Path

```mermaid
graph LR
    DUMMY["dummy_data<br/>dummy_label"]
    FWD2["net dummy_data"]
    DPRED["dummy_pred"]
    SOFT["F.softmax dummy_label"]
    DONEHOT["dummy_onehot_label"]
    DLOSS["criterion dummy_pred, dummy_onehot_label"]
    DY["dummy_loss"]
    DGRAD["torch.autograd.grad dummy_loss, net.parameters<br/>create_graph=True"]
    DSTORE["dummy_dy_dx"]
    
    DUMMY --> FWD2
    FWD2 --> DPRED
    DUMMY --> SOFT
    SOFT --> DONEHOT
    DPRED --> DLOSS
    DONEHOT --> DLOSS
    DLOSS --> DY
    DY --> DGRAD
    DGRAD --> DSTORE
```

**Sources:** [main.py:80-83]()

The key difference is that dummy gradient computation uses `create_graph=True` to enable second-order differentiation, allowing gradients of `grad_diff` with respect to `dummy_data` and `dummy_label` to be computed.

## Summary

The implementation architecture follows a simple three-module design with clear separation of concerns:

- **`main.py`**: Orchestration and attack execution logic
- **`models/vision.py`**: Neural network architectures (shared model)
- **`utils.py`**: Data processing utilities

The attack workflow is sequential: load data → compute original gradients → initialize random dummy data → optimize dummy data via gradient matching → visualize results. The LBFGS optimizer with a custom closure function performs the gradient matching by minimizing the L2 distance between dummy and original gradients over 300 iterations.

For detailed analysis of each subsystem, see [Main Script Walkthrough](#4.1), [Neural Network Models](#4.2), and [Utility Functions](#4.3).

---

