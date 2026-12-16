<!-- source: DeepWiki mcp.deepwiki.com · repo Gen-Verse/dLLM-RL · page 3 Architecture & Core Concepts · fetched 2026-12-07 -->

# Architecture & Core Concepts

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [assets/logo.png](assets/logo.png)

</details>



This document provides a comprehensive overview of the dLLM-RL framework's core architecture, fundamental concepts, and system components. It covers the supported model architectures, training methodologies, inference strategies, and how these components integrate to enable trajectory-aware reinforcement learning for diffusion language models.

For specific implementation details on training and evaluation workflows, see [Training & Fine-tuning](#5) and [Evaluation & Inference](#6). For detailed configuration options, see [Configuration System](#4).

## Framework Overview

The dLLM-RL framework is built around **TraceRL**, a trajectory-aware reinforcement learning method specifically designed for diffusion language models. The system supports multiple model architectures and training methodologies through a unified, configuration-driven approach.

```mermaid
graph TB
    subgraph "Core Framework Components"
        A["TraceRL Engine"] --> B["Model Abstractions"]
        A --> C["Training Orchestration"]
        A --> D["Inference Engine"]
        
        B --> E["TraDo/SDAR Models"]
        B --> F["Dream/DiffuCoder Models"] 
        B --> G["LLaDA/MMaDA Models"]
        
        C --> H["rl.py"]
        C --> I["multinode_rl.py"]
        C --> J["train/sft_*.py"]
        
        D --> K["block_diffusion_generate"]
        D --> L["Static/Dynamic Sampling"]
    end
    
    subgraph "Configuration & Data"
        M["configs/*.yaml"] --> A
        N["data/*.py"] --> A
        O["sample/*.py"] --> D
    end
    
    subgraph "Supporting Infrastructure"
        P["DeepSpeed Integration"] --> C
        Q["KV-Cache Optimization"] --> D
        R["JetEngine Acceleration"] --> D
        S["Trace Visualization"] --> D
    end
```

**Sources:** [README.md:1-261]()

## Model Architecture Support Matrix

The framework supports three distinct model architecture families, each with different capabilities and training method compatibility:

```mermaid
graph LR
    subgraph "Model Architectures"
        A["TraDo/SDAR<br/>Block Attention"]
        B["Dream/DiffuCoder<br/>Adapted Full-Attention"]
        C["LLaDA/MMaDA<br/>Pretrained Full-Attention"]
    end
    
    subgraph "Training Methods"
        D["TraceRL"]
        E["Random Masking RL"]
        F["Coupled RL"] 
        G["Semi-AR SFT"]
        H["Random Masking SFT"]
        I["AR Training"]
    end
    
    subgraph "Inference Strategies"
        J["Block Diffusion"]
        K["Static Sampling"]
        L["Dynamic Sampling"]
    end
    
    A --> D
    A --> E
    A --> F
    A --> G
    A --> J
    A --> K
    A --> L
    
    B --> E
    B --> G
    B --> H
    B --> I
    B --> J
    B --> K
    B --> L
    
    C --> E
    C --> G
    C --> H
    C --> J
    C --> K
    C --> L
```

### TraDo/SDAR Models (Block Attention)
- **Full method support**: All training methods and inference strategies
- **Key feature**: Block attention mechanism enables efficient TraceRL training
- **Configuration files**: `configs/sdar_eval.yaml`, `configs/rl_sdar.yaml`, `configs/sft_sdar.yaml`
- **Training script**: `train/sft_sdar.py`

### Dream/DiffuCoder Models (Adapted Full-Attention)
- **Limited RL support**: Requires shrinkage parameter `s` for TraceRL
- **SFT support**: Semi-AR, random masking, and standard AR training
- **Configuration files**: `configs/dream_eval.yaml`, `configs/sft_dream.yaml`
- **Training script**: `train/sft_dream.py`

### LLaDA/MMaDA Models (Pretrained Full-Attention)
- **SFT-focused**: Primarily supports supervised fine-tuning approaches
- **RL support**: Limited to random masking RL
- **Configuration files**: `configs/llada_eval.yaml`, `configs/sft_llada.yaml`

**Sources:** [README.md:38-40](), [README.md:204-208]()

## TraceRL: Core Training Methodology

TraceRL represents the framework's primary innovation - a trajectory-aware reinforcement learning method that optimizes policies based on how they generate token sequences in diffusion models.

```mermaid
graph TD
    subgraph "TraceRL Architecture"
        A["Trajectory Sampling"] --> B["State Representation"]
        B --> C["Action Space<br/>(Token Unmasking)"]
        C --> D["Reward Calculation"]
        D --> E["Policy Optimization"]
        E --> F["Value Model<br/>(Optional)"]
        F --> A
    end
    
    subgraph "Implementation Components"
        G["rl.py<br/>Single-node orchestration"] --> H["train/rl_trainer.py"]
        I["multinode_rl.py<br/>Multi-node orchestration"] --> H
        H --> J["reward/*.py<br/>Reward computation"]
        H --> K["sample/*.py<br/>Trajectory generation"]
        J --> L["execute/*.py<br/>Code execution"]
    end
    
    subgraph "Model-Specific Adaptations"
        M["Block Attention<br/>(TraDo/SDAR)"] --> N["Direct Training"]
        O["Full Attention<br/>(Dream/etc)"] --> P["Shrinkage Parameter s"]
        P --> Q["Aggregated Steps"]
    end
    
    A --> G
    A --> I
```

### Key TraceRL Features

1. **Trajectory-Aware Optimization**: Considers the full generation path, not just final outputs
2. **Diffusion Value Model**: Optional component that reduces variance and improves training stability
3. **Block Attention Efficiency**: Native support for block attention models enables efficient training
4. **Shrinkage Parameter**: Enables adaptation to full-attention models by aggregating neighboring steps

### TraceRL vs Alternative Methods

The framework also supports alternative RL approaches:

- **Random Masking RL**: PPO-like objective with randomly masked training data
- **Coupled RL**: Enhances random masking by adding complementary masking patterns
- **Standard SFT**: Semi-autoregressive and autoregressive supervised fine-tuning

**Sources:** [README.md:47-48](), [README.md:170-177]()

## Inference and Generation System

The inference system centers around the `block_diffusion_generate` function, which implements iterative token unmasking with multiple sampling strategies.

```mermaid
graph TB
    subgraph "Generation Pipeline"
        A["Input Prompt"] --> B["block_diffusion_generate"]
        B --> C["Masking Strategy"]
        C --> D["Denoising Steps"]
        D --> E["Confidence Evaluation"]
        E --> F["Token Selection"]
        F --> G["Iteration Control"]
        G --> H["Final Output"]
    end
    
    subgraph "Sampling Strategies"
        I["Static Sampling<br/>Fixed tokens per step"]
        J["Dynamic Sampling<br/>Confidence-based"]
        K["Remasking Strategies<br/>low_confidence_dynamic"]
    end
    
    subgraph "Acceleration Components"
        L["KV-Cache Optimization"] --> B
        M["JetEngine<br/>(nano-vllm based)"] --> B
        N["Multi-node Support"] --> B
    end
    
    subgraph "Visualization & Analysis"
        O["get_trace_viewer.py"] --> P["trace.viewer.html"]
        Q["Trace Generation"] --> O
    end
    
    C --> I
    C --> J
    C --> K
    
    B --> Q
```

### Generation Parameters

Key parameters controlled through configuration:

- `gen_length`: Maximum generation length
- `block_length`: Tokens unmasked per denoising step
- `denoising_steps`: Number of iterative refinement steps
- `temperature`, `top_k`, `top_p`: Sampling hyperparameters
- `remasking_strategy`: Controls which tokens get remasked
- `confidence_threshold`: Threshold for dynamic sampling decisions

### Acceleration Features

- **KV-Cache**: Optimized attention computation for iterative generation
- **JetEngine**: nano-vllm based acceleration for inference
- **Multi-node**: Distributed inference support via `multinode_eval.py`

**Sources:** [README.md:62-96](), [README.md:139-144]()

## Configuration Architecture

The framework uses a comprehensive YAML-based configuration system that controls all aspects of training and evaluation.

```mermaid
graph LR
    subgraph "Configuration Hierarchy"
        A["configs/readme.md<br/>Documentation"] --> B["Model-Specific Configs"]
        B --> C["sdar_eval.yaml<br/>sdar_rl.yaml<br/>sft_sdar.yaml"]
        B --> D["dream_eval.yaml<br/>sft_dream.yaml"]
        B --> E["llada_eval.yaml<br/>sft_llada.yaml"]
    end
    
    subgraph "System Configs"
        F["accelerate_configs/<br/>deepspeed_zero3.yaml"]
        G["Multi-node Environment<br/>Variables"]
    end
    
    subgraph "Orchestration Scripts"
        H["eval.py"] --> C
        H --> D
        H --> E
        I["rl.py"] --> C
        J["accelerate launch"] --> F
        K["multinode_*.py"] --> G
    end
    
    subgraph "Core Parameters"
        L["Model Settings"]
        M["Training Hyperparameters"] 
        N["Dataset Configuration"]
        O["Generation Parameters"]
        P["Hardware Settings"]
    end
    
    C --> L
    C --> M
    C --> N
    C --> O
    F --> P
```

### Configuration Categories

1. **Model Configuration**: Architecture-specific settings, checkpoint paths, tokenizer configuration
2. **Training Configuration**: Learning rates, batch sizes, gradient accumulation, training strategies
3. **Dataset Configuration**: Data paths, preprocessing options, task-specific settings
4. **Generation Configuration**: Sampling strategies, generation lengths, inference parameters
5. **System Configuration**: Multi-node setup, DeepSpeed settings, hardware optimization

**Sources:** [README.md:127-128](), [README.md:132-136]()

## Data Pipeline and Processing

The framework includes comprehensive data management capabilities supporting both training and evaluation datasets.

```mermaid
graph TB
    subgraph "Data Management"
        A["data/download_data.py"] --> B["Dataset Downloads"]
        B --> C["MATH500<br/>GSM8K<br/>AIME2024"]
        B --> D["LiveCodeBench<br/>HumanEval<br/>MBPP"] 
        B --> E["MATH_train<br/>PrimeIntellect"]
        
        F["data/preprocess_sft.ipynb"] --> G["SFT Preprocessing"]
        G --> H["Training Data"]
    end
    
    subgraph "Dataset Categories"
        I["Math Datasets"] --> C
        J["Code Datasets"] --> D
        K["Training Datasets"] --> E
    end
    
    subgraph "Processing Pipeline"
        L["Raw Data"] --> M["Format Conversion"]
        M --> N["Task-Specific Processing"]
        N --> O["Training Ready Data"]
    end
    
    H --> O
```

### Supported Datasets

**Mathematics:**
- MATH500: Evaluation benchmark
- GSM8K: Grade school math problems
- AIME2024: Advanced math competition problems
- MATH_train: Training data for mathematical reasoning

**Coding:**
- LiveCodeBench: Live coding evaluation
- HumanEval: Code generation benchmark  
- MBPP: Python programming problems

**Training:**
- PrimeIntellect: Large-scale training corpus
- Custom preprocessing for SFT and RL training

**Sources:** [README.md:119-125]()

## Multi-Node and Distributed Training

The framework provides comprehensive support for distributed training and evaluation across multiple nodes.

```mermaid
graph TB
    subgraph "Distributed Architecture"
        A["Control Node<br/>(MLP_ROLE_INDEX=0)"] --> B["Worker Nodes<br/>(MLP_ROLE_INDEX>0)"]
        
        C["multinode_rl.py"] --> A
        D["multinode_eval.py"] --> A
        
        E["DeepSpeed Zero3"] --> F["Memory Distribution"]
        F --> G["Gradient Synchronization"]
        G --> H["Model Parallelism"]
    end
    
    subgraph "Configuration Components"
        I["accelerate_configs/<br/>4_node_8_gpus_deepspeed_zero3.yaml"] --> E
        J["Environment Variables<br/>MLP_WORKER_NUM<br/>MLP_WORKER_0_HOST<br/>MLP_WORKER_0_PORT"] --> A
    end
    
    subgraph "Training Scripts"
        K["train/sft_*.py"] --> L["Distributed SFT"]
        M["RL Training Logic"] --> N["Distributed RL"]
        O["Evaluation Logic"] --> P["Distributed Evaluation"]
    end
    
    C --> M
    D --> O
    I --> K
```

### Distributed Features

- **Control Node Architecture**: First node coordinates others
- **DeepSpeed Integration**: Zero3 optimization for memory efficiency
- **Environment-Based Configuration**: Uses standard distributed environment variables
- **Unified Interface**: Same configuration files work for single-node and multi-node

**Sources:** [README.md:179-186](), [README.md:212-222]()

## Component Integration and Data Flow

This diagram shows how the major system components integrate and data flows through the framework:

```mermaid
flowchart TD
    subgraph "Input Layer"
        A["configs/*.yaml<br/>Configuration"] --> B["Data Pipeline"]
        C["data/download_data.py<br/>Dataset Management"] --> B
    end
    
    subgraph "Core Processing"
        B --> D["Training Orchestration<br/>rl.py, train/*.py"]
        B --> E["Evaluation Orchestration<br/>eval.py, multinode_eval.py"]
        
        D --> F["Model Training<br/>TraceRL/SFT/RL Methods"]
        F --> G["Model Checkpoints<br/>Saved Models"]
        
        E --> H["Inference Engine<br/>block_diffusion_generate"]
        G --> H
    end
    
    subgraph "Output Layer"
        H --> I["Generated Text<br/>Evaluation Results"]
        H --> J["Trace Visualization<br/>sample/trace_viewer.html"]
        F --> K["Training Metrics<br/>Loss/Reward Curves"]
    end
    
    subgraph "Acceleration & Optimization"
        L["KV-Cache<br/>JetEngine"] --> H
        M["DeepSpeed<br/>Multi-node"] --> D
        M --> E
    end
```

**Sources:** [README.md:1-261]()

---

