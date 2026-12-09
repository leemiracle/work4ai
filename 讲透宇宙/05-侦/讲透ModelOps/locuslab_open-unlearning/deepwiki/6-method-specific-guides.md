<!-- source: DeepWiki mcp.deepwiki.com · repo locuslab/open-unlearning · page 6 Method-Specific Guides · fetched 2026-11-28 -->

# Method-Specific Guides

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [community/methods/SatImp/README.md](community/methods/SatImp/README.md)
- [community/methods/SatImp/run.sh](community/methods/SatImp/run.sh)
- [community/methods/UNDIAL/README.md](community/methods/UNDIAL/README.md)
- [community/methods/UNDIAL/run.sh](community/methods/UNDIAL/run.sh)
- [community/methods/WGA/README.md](community/methods/WGA/README.md)
- [community/methods/WGA/run.sh](community/methods/WGA/run.sh)
- [configs/trainer/SatImp.yaml](configs/trainer/SatImp.yaml)
- [configs/trainer/UNDIAL.yaml](configs/trainer/UNDIAL.yaml)
- [configs/trainer/WGA.yaml](configs/trainer/WGA.yaml)
- [src/trainer/unlearn/satimp.py](src/trainer/unlearn/satimp.py)
- [src/trainer/unlearn/undial.py](src/trainer/unlearn/undial.py)
- [src/trainer/unlearn/wga.py](src/trainer/unlearn/wga.py)

</details>



This document provides detailed implementation guides for individual unlearning methods in the framework. Each method implements a specific approach to machine unlearning with distinct loss functions, hyperparameter configurations, and training procedures.

For general information about the unlearning framework architecture, see [Core Components](#3). For evaluation workflows and benchmarking, see [Benchmarks and Evaluation](#4). For running experiments with these methods, see [Running Experiments](#5).

## Method Implementation Architecture

The framework organizes unlearning methods through a consistent inheritance hierarchy and configuration system. All methods inherit from base trainer classes and implement method-specific loss functions.

### Method Class Hierarchy

```mermaid
graph TD
    UT["UnlearnTrainer"] --> FT["FinetuneTrainer"]
    UT --> GD["GradDiff"]
    
    GD --> WGA["WGA"]
    GD --> SI["SatImp"] 
    GD --> UN["UNDIAL"]
    
    subgraph "Loss Functions"
        WGA --> WL["compute_wga_loss"]
        SI --> SL["compute_satimp_loss"]
        UN --> UL["compute_undial_loss"]
    end
    
    subgraph "Configuration Files"
        WGA --> WC["configs/trainer/WGA.yaml"]
        SI --> SC["configs/trainer/SatImp.yaml"]
        UN --> UC["configs/trainer/UNDIAL.yaml"]
    end
    
    subgraph "Community Methods"
        WGA --> WR["community/methods/WGA/"]
        SI --> SR["community/methods/SatImp/"]
        UN --> UR["community/methods/UNDIAL/"]
    end
```

Sources: [src/trainer/unlearn/wga.py:1-37](), [src/trainer/unlearn/satimp.py:1-38](), [src/trainer/unlearn/undial.py:1-28](), [configs/trainer/WGA.yaml:1-14](), [configs/trainer/SatImp.yaml:1-15](), [configs/trainer/UNDIAL.yaml:1-12]()

### Common Method Patterns

All gradient-based methods follow consistent patterns for loss computation and parameter management:

| Component | Pattern | Purpose |
|-----------|---------|---------|
| **Loss Structure** | `gamma * forget_loss + alpha * retain_loss` | Balance forgetting and retention |
| **Reference Model** | `self._prepare_ref_model(self.model)` | Baseline for comparative losses |
| **Input Processing** | Extract `input_ids`, `attention_mask`, `labels` | Standardized data handling |
| **Method Parameters** | `beta`, `alpha`, `gamma` variations | Method-specific hyperparameters |

## WGA (Weighted Gradient Ascent)

WGA implements a gradient perspective approach to unlearning with weighted loss functions.

### Implementation Details

The `WGA` class extends `GradDiff` with specialized loss computation:

```mermaid
graph LR
    subgraph "WGA Method Flow"
        FI["forget_inputs"] --> WL["compute_wga_loss"]
        RI["retain_inputs"] --> RL["compute_retain_loss"]
        WL --> FL["forget_loss"]
        RL --> RtL["retain_loss"]
        FL --> CL["Combined Loss"]
        RtL --> CL
        CL --> O["Output"]
    end
    
    subgraph "Parameters"
        B["beta=1.0"] --> WL
        G["gamma=1.0"] --> CL
        A["alpha=1.0"] --> CL
    end
```

**Key Parameters:**
- `beta`: Controls the strength of the WGA loss function
- `gamma`: Weight for forget loss (default: 1.0)
- `alpha`: Weight for retain loss (default: 1.0)

**Configuration:** [configs/trainer/WGA.yaml:1-14]()

**Hyperparameter Search:** The method supports grid search over learning rates (1e-5) and alpha values (1.0, 0.1, 10.0) as shown in [community/methods/WGA/run.sh:26-28]().

Sources: [src/trainer/unlearn/wga.py:5-36](), [configs/trainer/WGA.yaml:4-14](), [community/methods/WGA/README.md:1-22]()

## SatImp (Satisfying Importance)

SatImp implements loss reweighting criteria to enhance unlearning effectiveness with dual beta parameters.

### Implementation Details

The `SatImp` class uses two beta parameters for more fine-grained control:

```mermaid
graph LR
    subgraph "SatImp Method Flow"
        FI["forget_inputs"] --> SL["compute_satimp_loss"]
        RI["retain_inputs"] --> RL["compute_retain_loss"]
        SL --> FL["forget_loss"]
        RL --> RtL["retain_loss"]
        FL --> CL["Combined Loss"]
        RtL --> CL
        CL --> O["Output"]
    end
    
    subgraph "Parameters"
        B1["beta1=5.0"] --> SL
        B2["beta2=1.0"] --> SL
        G["gamma=1.0"] --> CL
        A["alpha=0.1"] --> CL
    end
```

**Key Parameters:**
- `beta1`: Primary loss reweighting parameter (default: 5.0)
- `beta2`: Secondary loss reweighting parameter (default: 1.0)
- `gamma`: Weight for forget loss (default: 1.0)
- `alpha`: Weight for retain loss (default: 0.1)

**Special Considerations:**
- Uses two beta parameters unlike other methods
- Lower alpha (0.1) emphasizes forgetting over retention
- Hyperparameter search includes both beta values: [community/methods/SatImp/run.sh:28-29]()

Sources: [src/trainer/unlearn/satimp.py:6-37](), [configs/trainer/SatImp.yaml:10-15](), [community/methods/SatImp/README.md:7-9]()

## UNDIAL (Self-Distillation with Adjusted Logits)

UNDIAL implements self-distillation with adjusted logits for robust unlearning using knowledge distillation principles.

### Implementation Details

The `UNDIAL` class focuses on self-distillation without explicit retain loss:

```mermaid
graph LR
    subgraph "UNDIAL Method Flow"
        FI["forget_inputs"] --> UL["compute_undial_loss"]
        RM["ref_model"] --> UL
        M["model"] --> UL
        RI["retain_inputs"] --> RL["compute_retain_loss"]
        UL --> FL["forget_loss"]
        RL --> RtL["retain_loss"]
        FL --> CL["Combined Loss"]
        RtL --> CL
        CL --> O["Output"]
    end
    
    subgraph "Parameters"
        B["beta=10.0"] --> UL
        G["gamma=1.0"] --> CL
        A["alpha=0.0"] --> CL
    end
```

**Key Parameters:**
- `beta`: Strength of penalty for memorized tokens (typical range: 3-30)
- `gamma`: Weight for forget loss (default: 1.0)
- `alpha`: Weight for retain loss (default: 0.0 - no retain loss)

**Unique Characteristics:**
- Uses self-distillation approach with reference model comparison
- Originally designed without retain set usage (`alpha=0.0`)
- Higher learning rates: [1e-5, 1e-4, 3e-4] vs other methods
- Extensive hyperparameter search: [community/methods/UNDIAL/run.sh:26-28]()

Sources: [src/trainer/unlearn/undial.py:5-27](), [configs/trainer/UNDIAL.yaml:8-12](), [community/methods/UNDIAL/README.md:6-10]()

## Method Execution Patterns

### Configuration and Training Flow

```mermaid
graph TD
    subgraph "Configuration Resolution"
        CC["Command Line"] --> HC["Hydra Config"]
        TC["Trainer Config"] --> HC
        EC["Experiment Config"] --> HC
        HC --> MI["Method Instantiation"]
    end
    
    subgraph "Training Execution"
        MI --> TL["Training Loop"]
        TL --> CL["Compute Loss"]
        CL --> BP["Backpropagation"]
        BP --> UW["Update Weights"]
        UW --> TL
    end
    
    subgraph "Method-Specific Loss"
        FD["Forget Data"] --> CL
        RD["Retain Data"] --> CL
        MP["Method Parameters"] --> CL
        RM["Reference Model"] --> CL
    end
    
    subgraph "Evaluation"
        UW --> E["Evaluation"]
        E --> M["Metrics"]
        M --> R["Results"]
    end
```

### Common Execution Scripts

Each method includes standardized execution scripts in `community/methods/*/run.sh` with consistent patterns:

| Script Section | Purpose | Common Parameters |
|----------------|---------|-------------------|
| **Model Selection** | Define target models | `Llama-3.2-1B-Instruct` |
| **Data Splits** | Configure forget/retain ratios | `forget10/retain90`, `forget05/retain95`, `forget01/retain99` |
| **Hyperparameter Grid** | Search space definition | Learning rates, alpha, beta values |
| **Training Command** | Execute unlearning | `python src/train.py --config-name=unlearn.yaml` |
| **Evaluation Command** | Assess results | `python src/eval.py experiment=eval/tofu/default.yaml` |

Sources: [community/methods/WGA/run.sh:10-78](), [community/methods/SatImp/run.sh:10-79](), [community/methods/UNDIAL/run.sh:10-78]()

## Method-Specific Hyperparameter Guidelines

### Learning Rate Recommendations

| Method | Recommended LR | Search Range | Notes |
|--------|---------------|--------------|-------|
| **WGA** | 1e-5 | [1e-5] | Conservative single value |
| **SatImp** | 1e-5 | [1e-5] | Conservative for dual-beta approach |
| **UNDIAL** | 1e-4 | [1e-5, 1e-4, 3e-4] | Higher LR for self-distillation |

### Method-Specific Parameter Tuning

**WGA Parameters:**
- `beta=1.0`: Core WGA strength parameter
- `alpha=[1.0, 0.1, 10.0]`: Retain loss weighting search
- `gamma=1.0`: Forget loss weight (typically fixed)

**SatImp Parameters:**
- `beta1=[5.0, 6.0]`: Primary reweighting strength
- `beta2=1.0`: Secondary parameter (typically fixed)
- `alpha=[1.0, 0.1, 0.01]`: Retain weighting with broader search

**UNDIAL Parameters:**
- `beta=[3, 10, 30]`: Penalty strength with wide search range
- `alpha=[1, 2, 5]`: Retain weighting (despite default 0.0)
- Focus on self-distillation strength over retention

Sources: [community/methods/WGA/run.sh:26-28](), [community/methods/SatImp/run.sh:27-29](), [community/methods/UNDIAL/run.sh:26-28]()

---

