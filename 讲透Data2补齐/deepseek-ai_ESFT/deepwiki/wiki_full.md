# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



This page provides an introduction to Expert-Specialized Fine-Tuning (ESFT), explaining its purpose, key concepts, architecture, and workflow. ESFT is a technique for efficiently fine-tuning Large Language Models (LLMs) with Mixture-of-Experts (MoE) architecture.

## Purpose and Scope

ESFT aims to customize MoE-based LLMs by selectively training only task-relevant experts within the model architecture. This approach allows for:

- More efficient fine-tuning with reduced computational resources
- Improved performance on specific tasks
- Smaller storage footprint for fine-tuned models
- Preservation of general capabilities through targeted adaptation

For detailed information on specific components, see [Expert Evaluation System](#2), [Training System](#3), and [Model Architecture](#4). For practical usage information, see [Usage Guide](#5).

## Key Concepts

### Mixture-of-Experts Architecture

MoE architectures contain multiple specialized neural networks (experts) and a router that directs input to the appropriate experts. This architecture enables larger models without proportionally increasing computational costs during inference, as only a subset of experts are activated for each input.

### Expert Specialization

The key insight behind ESFT is that different experts in an MoE model specialize in different types of knowledge or tasks. When fine-tuning for a specific task, not all experts are equally important. ESFT identifies which experts are most relevant for a given task and selectively trains only those experts.

## System Architecture

The following diagram illustrates the high-level architecture of the ESFT system:

### ESFT System Components
```mermaid
graph TD
    subgraph "Core_ESFT_System"
        A["Evaluation System"] --> B["Expert Selection System"]
        B --> C["Training System"]
    end
    
    subgraph "Evaluation_Components"
        A1["eval_multigpu.py"] 
        A2["scripts/eval.sh"]
    end
    
    subgraph "Expert_Selection_Components"
        B1["get_expert_scores.py"]
        B2["generate_expert_config.py"]
        B3["scripts/eval_expert.sh"]
        
        B1 --> B2
        B3 --> B1
    end
    
    subgraph "Training_Components"
        C1["train.py"]
        C2["train_ep.py"]
        C3["scripts/train.sh"]
        C4["scripts/train_ep.sh"]
        
        C3 --> C1
        C4 --> C2
    end
    
    subgraph "Model_Components"
        D1["DeepseekV2Model"]
        D2["DeepseekV2ForCausalLM"]
        D3["esft.py: to_esft()"]
        
        D3 --> D1
        D3 --> D2
    end
    
    A --- D
    B --- D
    C --- D
```

Sources: [README.md:39-95](), [eval_multigpu.py](), [get_expert_scores.py](), [generate_expert_config.py](), [train.py](), [train_ep.py]()

The ESFT system consists of three main subsystems:

1. **Evaluation System**: Evaluates the model's performance on specific tasks and datasets
2. **Expert Selection System**: Analyzes expert utilization and generates configurations for selective training
3. **Training System**: Fine-tunes the model using the expert configurations

## ESFT Workflow

The following diagram shows the end-to-end workflow of the ESFT system:

### End-to-End ESFT Process
```mermaid
flowchart LR
    A["Base MoE Model"] --> B["Model Evaluation"]
    B --> C["Expert Scoring"]
    C --> D["Expert Configuration"]
    D --> E["Specialized Training"]
    E --> F["Task-Specialized Model"]
    
    subgraph "Inputs"
        G1["Evaluation Dataset"]
        G2["Base Model Path"]
        G3["Training Dataset"]
        G4["Training Config"]
    end
    
    G1 --> B
    G2 --> A
    G3 --> E
    G4 --> E
    
    B -.implemented by.-> B1["eval_multigpu.py"]
    C -.implemented by.-> C1["get_expert_scores.py"]
    D -.implemented by.-> D1["generate_expert_config.py"]
    E -.implemented by.-> E1["train.py/train_ep.py"]
```

Sources: [README.md:39-95](), [eval_multigpu.py](), [get_expert_scores.py](), [generate_expert_config.py](), [train.py](), [train_ep.py]()

The workflow consists of these key steps:

1. **Evaluation**: Assess the base model's performance on specific tasks and collect information about expert activations.
2. **Expert Scoring**: Calculate scores for each expert based on their activation patterns during evaluation.
3. **Configuration Generation**: Create a configuration file that specifies which experts to train for the target task.
4. **Specialized Training**: Fine-tune the model using only the selected experts, keeping others frozen.

## Model Architecture and ESFT Adaptation

The following diagram illustrates how ESFT adapts the DeepseekV2 MoE model architecture:

### ESFT Model Adaptation
```mermaid
graph TD
    subgraph "DeepseekV2_MoE_Architecture"
        A["DeepseekV2Model"] --> B["Embedding Layer"]
        A --> C["DeepseekV2DecoderLayer x N"]
        C --> D1["Self-Attention"]
        C --> D2["MoE Feed-Forward"]
        C --> D3["Layer Normalization"]
        
        subgraph "MoE_Feed-Forward_Layer"
            D2 --> E1["Expert 1"]
            D2 --> E2["Expert 2"]
            D2 --> E3["Expert 3..."]
            D2 --> E4["Expert N"]
            E1 --> F["Router/Gate"]
            E2 --> F
            E3 --> F
            E4 --> F
        end
    end
    
    subgraph "ESFT_Transformation"
        G["to_esft() function"] --> H["Expert Selection"]
        H --> I1["Expert 1: Trainable"]
        H --> I2["Expert 2: Frozen"]
        H --> I3["Expert 3: Trainable"]
        H --> I4["Remaining: Frozen"]
        
        J["expert_config.json"] --> G
    end
```

Sources: [esft.py]()

The ESFT technique adapts the DeepseekV2 MoE model by:
1. Loading an expert configuration file generated during the expert selection phase
2. Applying the configuration using the `to_esft()` function in `esft.py`
3. Selectively enabling training for specific experts while keeping others frozen
4. Preserving the original model architecture while modifying only the training behavior

## Expert Configuration Format

The expert configuration is a JSON file that specifies which experts should be trained for a specific task:

```json
{
  "layer_0": {
    "experts": [0, 2, 5, 7]
  },
  "layer_1": {
    "experts": [1, 3, 6]
  },
  ...
}
```

This configuration specifies that for layer 0, experts 0, 2, 5, and 7 should be trained, while for layer 1, experts 1, 3, and 6 should be trained. All other experts remain frozen during training.

Sources: [generate_expert_config.py]()

## Key Scripts and Their Interactions

The following diagram shows how the key scripts in the ESFT system interact:

### ESFT Script Interactions
```mermaid
flowchart TD
    subgraph "Evaluation"
        A1["eval_multigpu.py"] --> A2["Evaluates model on datasets"]
        A3["scripts/eval.sh"] --> A1
    end
    
    subgraph "Expert_Selection"
        B1["scripts/eval_expert.sh"] --> B2["get_expert_scores.py"]
        B2 --> B3["Calculates expert activation scores"]
        B3 --> B4["generate_expert_config.py"]
        B4 --> B5["Generates expert_config.json"]
    end
    
    subgraph "Training"
        C1["scripts/train.sh"] --> C2["train.py"]
        C3["scripts/train_ep.sh"] --> C4["train_ep.py"]
        C2 --> C5["Standard training"]
        C4 --> C6["Expert-parallel training"]
    end
    
    subgraph "Model"
        D1["esft.py: to_esft()"] --> D2["Applies expert config to model"]
        D3["modeling_deepseek.py"] --> D4["DeepseekV2ForCausalLM"]
    end
    
    B5 --> C2
    B5 --> C4
    C2 --> D1
    C4 --> D1
```

Sources: [README.md:39-95](), [eval_multigpu.py](), [get_expert_scores.py](), [generate_expert_config.py](), [train.py](), [train_ep.py](), [esft.py]()

ESFT provides scripts for each step of the workflow:

1. **Evaluation Scripts**: 
   - `eval_multigpu.py`: Evaluates model performance on various datasets
   - `scripts/eval.sh`: Shell script for running evaluations with predefined configurations

2. **Expert Selection Scripts**:
   - `get_expert_scores.py`: Calculates scores for each expert based on evaluation results
   - `generate_expert_config.py`: Generates expert configuration based on scores
   - `scripts/eval_expert.sh`: Shell script for running expert evaluation

3. **Training Scripts**:
   - `train.py`: Standard training process
   - `train_ep.py`: Expert-parallel training optimized for multi-GPU setups
   - Shell scripts for executing training with predefined configurations

## System Requirements and Setup

To use ESFT, you need:
- Python environment with PyTorch, Transformers, and related libraries
- GPU resources (multi-GPU setup recommended for larger models)
- A DeepseekV2 model or other compatible MoE model

Basic installation steps:
```bash
git clone https://github.com/deepseek-ai/ESFT.git
cd esft
pip install transformers torch safetensors accelerate
```

For more detailed setup and usage instructions, see [Usage Guide](#5).

Sources: [README.md:20-35]()

---

# Page: System Architecture

# System Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [eval_multigpu.py](eval_multigpu.py)
- [train_ep.py](train_ep.py)

</details>



## Purpose and Scope

This document outlines the overall architecture of the Expert-Specialized Fine-Tuning (ESFT) system. It describes the major components, their interactions, and the underlying infrastructure that enables efficient fine-tuning of Large Language Models (LLMs) with Mixture-of-Experts (MoE) architectures by adjusting only task-relevant parts. For details on the end-to-end workflow, see [Workflow](#1.2).

## High-Level Architecture Overview

The ESFT system consists of four main architectural components that work together to enable efficient fine-tuning of MoE-based language models:

```mermaid
graph TD
    subgraph "Core ESFT System"
        A["Evaluation System"] --> B["Expert Selection System"]
        B --> C["Training System"]
        D["Model Architecture"] --- A
        D --- B
        D --- C
    end
    
    subgraph "Evaluation System"
        A1["eval_multigpu.py"] 
        A2["Evaluator Classes"]
        A3["Multi-GPU Parallelism"]
    end
    
    subgraph "Expert Selection System"
        B1["get_expert_scores.py"]
        B2["generate_expert_config.py"]
        B3["Expert Config JSON"]
    end
    
    subgraph "Training System"
        C1["train.py"] 
        C2["train_ep.py"]
        C3["Expert Parallelism"]
        C4["Gradient Synchronization"]
    end
    
    subgraph "Model Architecture"
        D1["DeepseekV2ForCausalLM"]
        D2["MoE Layer"]
        D3["esft.py: to_esft()"]
    end
    
    A --- A1
    A --- A2
    A --- A3
    
    B --- B1
    B --- B2
    B --- B3
    
    C --- C1
    C --- C2
    C --- C3
    C --- C4
    
    D --- D1
    D --- D2
    D --- D3
```

**Diagram Title: High-Level ESFT System Architecture**

Sources: [README.md:39-56](), [train_ep.py:1-21](), [eval_multigpu.py:1-21]()

## Core Components

### 1. Evaluation System

The Evaluation System assesses model performance on various tasks and datasets. It utilizes multi-GPU parallelism to efficiently evaluate models across multiple devices.

Key components:
- **eval_multigpu.py**: Main script that orchestrates the evaluation process
- **Evaluator classes**: Task-specific evaluation implementations (IntentEvaluator, SummaryEvaluator, etc.)
- **Multi-GPU dispatch**: Distributes model evaluation across multiple GPUs

```mermaid
graph TD
    subgraph "Evaluation System Architecture"
        A["eval_multigpu.py"] --> B["load_base_model()"]
        B --> C["add_adapter()"]
        C --> D["dispatch_model()"]
        D --> E["evaluator.evaluate()"]
        E --> F["Save Results"]
        
        G["Dataset"] --> E
        
        subgraph "Multi-Process Distribution"
            H["Process 0: GPUs 0,1"] 
            I["Process 1: GPUs 2,3"]
            J["Process N: GPUs 2N-2,2N-1"]
            
            H --> K["Subset of Dataset"]
            I --> L["Subset of Dataset"]
            J --> M["Subset of Dataset"]
        end
        
        D --> H
        D --> I
        D --> J
    end
```

**Diagram Title: Evaluation System Architecture**

Sources: [eval_multigpu.py:30-65](), [eval_multigpu.py:66-92]()

### 2. Expert Selection System

The Expert Selection System analyzes evaluation results to determine which experts are most relevant for specific tasks. It generates configurations that specify which experts to train and which to freeze.

Key components:
- **get_expert_scores.py**: Calculates scores for each expert based on evaluation metrics
- **generate_expert_config.py**: Creates configuration files that define which experts to train
- **Expert Config JSON**: Output configuration used by the training system

```mermaid
flowchart TD
    subgraph "Expert Selection System"
        A["get_expert_scores.py"] --> B["Expert Scoring"]
        B --> C["generate_expert_config.py"]
        C --> D["Expert Config JSON"]
        
        E["Evaluation Results"] --> B
        F["Score Function & Threshold"] --> C
    end
    
    D --> G["Training System"]
    
    subgraph "Expert Config Structure"
        H["expert_config.json"] --- I["experts: {layer_id: [enable_list]}"]
        H --- J["non_expert_modules: bool"]
    end
```

**Diagram Title: Expert Selection System**

Sources: [README.md:54-77]()

### 3. Training System

The Training System uses the expert configuration to selectively train only the task-relevant experts in the model. It supports both standard training and expert-parallel training for improved efficiency.

Key components:
- **train.py**: Standard training implementation
- **train_ep.py**: Expert-parallel training implementation
- **Expert Parallelism**: Distributes experts across GPUs for parallel training
- **Gradient Synchronization**: Custom gradient handling for expert parameters

```mermaid
graph TD
    subgraph "Training System Architecture"
        A["train_ep.py"] --> B["Load Base Model"]
        B --> C["to_esft(model, expert_config)"]
        C --> D["init_parallel_groups()"]
        D --> E["Prepare Dataset"]
        E --> F["Set Up Trainer"]
        F --> G["Custom Gradient Handling"]
        G --> H["Training Loop"]
        H --> I["Save Model"]
    end
    
    subgraph "Parallel Processing Groups"
        J["ep_group: Expert Parallel Group"]
        K["edp_group: Expert Data Parallel Group"]
    end
    
    D --> J
    D --> K
    
    L["expert_config.json"] --> C
    M["train_config.yaml"] --> F
```

**Diagram Title: Training System Architecture**

Sources: [train_ep.py:23-161](), [README.md:79-96]()

### 4. Model Architecture

The ESFT system adapts the DeepseekV2 model architecture, which features Mixture-of-Experts (MoE) layers. The adaptation process involves selectively enabling or freezing experts based on their relevance to the target task.

Key components:
- **DeepseekV2ForCausalLM**: Base model implementation
- **DeepseekV2MoE**: Mixture-of-Experts layer implementation
- **to_esft()**: Function that converts a standard model to an ESFT model

```mermaid
graph TD
    subgraph "Model Architecture"
        A["DeepseekV2ForCausalLM"] --> B["Embedding Layer"]
        A --> C["DeepseekV2DecoderLayer x N"]
        C --> D["Self-Attention"]
        C --> E["DeepseekV2MoE"]
        C --> F["Layer Norm"]
        
        E --> G["Router"]
        G --> H["Expert 1"]
        G --> I["Expert 2"]
        G --> J["..."]
        G --> K["Expert N"]
    end
    
    subgraph "ESFT Adaptation"
        L["to_esft(model, expert_config)"] --> M["Set requires_grad=False"]
        M --> N["Enable Selected Experts"]
        N --> O["Configure Gradient Synchronization"]
    end
    
    P["expert_config.json"] --> L
```

**Diagram Title: ESFT Model Architecture**

Sources: [train_ep.py:102-105]()

## Component Relationships and Data Flow

The following diagram illustrates how data flows through the ESFT system, from initial model evaluation to the final fine-tuned model:

```mermaid
flowchart LR
    A["Base Model\n(DeepseekV2ForCausalLM)"] --> B["Evaluation System\n(eval_multigpu.py)"]
    B --> C["Expert Scoring\n(get_expert_scores.py)"]
    C --> D["Expert Config Generation\n(generate_expert_config.py)"]
    D --> E["Training System\n(train.py/train_ep.py)"]
    E --> F["Fine-tuned Model"]
    
    G["Evaluation Dataset"] --> B
    H["Score Function Parameters"] --> D
    I["Training Dataset"] --> E
    J["Training Configuration"] --> E
    
    K["expert_config.json"] --> E
    
    subgraph "Core Data Flow"
        L["Model Performance"] --> M["Expert Scores"]
        M --> N["Expert Configuration"]
        N --> O["Selective Training"]
    end
    
    B -.- L
    C -.- M
    D -.- N
    E -.- O
```

**Diagram Title: ESFT System Data Flow**

Sources: [README.md:39-96]()

## Expert Parallelism Implementation

The ESFT system implements expert parallelism to efficiently distribute training across multiple GPUs. This is a key optimization that allows the system to scale to large models and datasets.

```mermaid
graph TD
    subgraph "Expert Parallelism Architecture"
        A["init_parallel_groups(ep_size)"] --> B["Create ep_group"]
        A --> C["Create edp_group"]
        
        D["Model with MoE Layers"] --> E["Assign ep_group to MoE Layers"]
        E --> F["Configure grad synchronization"]
        
        G["Train with Distributed Processing"] --> H["Forward Pass (Local Experts)"]
        H --> I["Backward Pass"]
        I --> J["Sync Gradients across edp_group"]
        
        K["Multiple Processes"] --> L["Process 0: Expert Group 1"]
        K --> M["Process 1: Expert Group 2"]
        K --> N["Process N: Expert Group N"]
    end
```

**Diagram Title: Expert Parallelism Implementation**

Sources: [train_ep.py:49-51](), [train_ep.py:103-120](), [train_ep.py:132-142]()

## Code to Architecture Mapping

This table maps the core architectural components to their corresponding code implementations:

| Component | Primary Implementation | Purpose |
|-----------|------------------------|---------|
| Evaluation System | [eval_multigpu.py]() | Evaluates model performance across multiple GPUs |
| Expert Selection | [scripts/expert/get_expert_scores.py](), [scripts/expert/generate_expert_config.py]() | Calculates expert relevance and generates configurations |
| Training System | [train.py](), [train_ep.py]() | Implements standard and expert-parallel training |
| Model Architecture | [esft.py](), [deepseek/modeling_deepseek.py]() | Defines model structure and ESFT adaptation |
| Parallel Processing | [utils.py:init_parallel_groups]() | Sets up distributed processing groups |

Sources: [README.md:39-96](), [train_ep.py:1-161](), [eval_multigpu.py:1-92]()

## Integration Points

The ESFT system integrates with several external components and libraries:

1. **DeepseekV2 Model**: The base MoE model architecture that ESFT adapts
2. **PyTorch Distributed**: For parallel training and gradient synchronization
3. **Hugging Face Transformers**: For model loading, tokenization, and training infrastructure
4. **Flash Attention 2**: For optimized attention implementation
5. **Task-specific evaluators**: For benchmarking model performance on different tasks

```mermaid
graph TD
    subgraph "ESFT System"
        A["Evaluation System"]
        B["Expert Selection"]
        C["Training System"]
        D["Model Architecture"]
    end
    
    subgraph "External Dependencies"
        E["PyTorch Distributed\n(torch.distributed)"]
        F["Hugging Face Transformers\n(Trainer, AutoModel)"]
        G["DeepseekV2 Model\n(deepseek.modeling_deepseek)"]
        H["Flash Attention 2"]
        I["Task Evaluators\n(benchmarks.*)"]
    end
    
    A --- I
    B --- G
    C --- E
    C --- F
    D --- G
    D --- H
```

**Diagram Title: ESFT External Integrations**

Sources: [train_ep.py:1-14](), [eval_multigpu.py:1-13]()

## Summary

The ESFT system architecture enables efficient fine-tuning of MoE-based language models by selectively training only the task-relevant experts. It consists of four main components: Evaluation System, Expert Selection System, Training System, and Model Architecture. The system supports multiple optimization techniques, including expert parallelism and distributed gradient synchronization, to improve training efficiency.

---

# Page: Workflow

# Workflow

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [scripts/eval_expert.sh](scripts/eval_expert.sh)
- [scripts/train.sh](scripts/train.sh)
- [scripts/train_ep.sh](scripts/train_ep.sh)

</details>



This document explains the end-to-end workflow of the ESFT (Expert-Specialized Fine-Tuning) system. It covers how to progress from a base MoE model through evaluation, expert selection, and specialized training to produce a fine-tuned model with only task-relevant experts active. For details on the system architecture, see [System Architecture](#1.1), and for in-depth information about expert evaluation, see [Expert Evaluation System](#2).

## ESFT Workflow Overview

The ESFT system follows a systematic workflow designed to identify and train only the most relevant experts for specific tasks within a Mixture-of-Experts (MoE) model architecture.

```mermaid
flowchart LR
    A["Base MoE Model"] --> B["1. Model Evaluation"]
    B --> C["2. Expert Scoring"]
    C --> D["3. Expert Configuration Generation"]
    D --> E["4. Specialized Training"]
    E --> F["Fine-tuned Model"]
    
    subgraph "Inputs"
        G1["Evaluation Dataset"]
        G2["Base Model Path"]
        G3["Training Dataset"]
        G4["Training Config"]
    end
    
    subgraph "Outputs"
        H1["Evaluation Results"]
        H2["Expert Scores"]
        H3["Expert Config JSON"]
        H4["Model Checkpoints"]
    end
    
    G1 --> B
    G2 --> A
    G2 --> E
    G3 --> E
    G4 --> E
    
    B --> H1
    C --> H2
    D --> H3
    E --> H4
    
    B -.implemented by.-> B1["eval_multigpu.py"]
    C -.implemented by.-> C1["scripts/expert/get_expert_scores.py"]
    D -.implemented by.-> D1["scripts/expert/generate_expert_config.py"]
    E -.implemented by.-> E1["train.py or train_ep.py"]
```

Sources: [README.md:40-97](), [scripts/eval_expert.sh:1-17]()

## 1. Model Evaluation

The first step in the ESFT workflow is to evaluate the base model's performance on specific tasks or datasets.

### Purpose
- Establish baseline performance
- Generate data needed for expert scoring
- Identify which tasks need improvement

### Implementation
Model evaluation is implemented in `eval_multigpu.py`, which can be executed through `scripts/eval.sh`. This script evaluates the model's performance on various datasets, leveraging multi-GPU parallelism for efficiency.

### Command Example
```bash
python eval_multigpu.py \
    --eval_dataset=translation \
    --base_model_path=deepseek-ai/ESFT-vanilla-lite \
    --adapter_dir=all_models/adapters/token/translation \
    --output_path=results/completions/token/translation.jsonl \
    --openai_api_key=YOUR_OPENAI_API_KEY
```

Sources: [README.md:40-51]()

## 2. Expert Scoring

After evaluation, the system calculates relevance scores for each expert in the MoE model to determine which experts contribute most to a specific task.

### Purpose
- Identify task-relevant experts
- Quantify the contribution of each expert
- Prepare data for expert configuration generation

### Implementation
Expert scoring is implemented in `scripts/expert/get_expert_scores.py`. This script analyzes the model's behavior when processing task-specific data, calculating relevance scores for each expert.

```mermaid
flowchart TD
    A["get_expert_scores.py"] --> B["Load Base Model"]
    B --> C["Process Evaluation Dataset"]
    C --> D["Calculate Expert Activation"]
    D --> E["Generate Expert Scores"]
    E --> F["Save Score Results"]
    
    subgraph "Key Parameters"
        G1["base_model_path"]
        G2["eval_dataset"]
        G3["n_sample_tokens"]
        G4["world_size & gpus_per_rank"]
    end
    
    G1 --> B
    G2 --> C
    G3 --> C
    G4 --> D
```

### Command Example
```bash
python scripts/expert/get_expert_scores.py \
    --eval_dataset=translation \
    --base_model_path=deepseek-ai/ESFT-vanilla-lite \
    --output_dir=results/expert_scores/translation \
    --n_sample_tokens=131072 \
    --world_size=4 \
    --gpus_per_rank=2
```

Sources: [README.md:54-65](), [scripts/eval_expert.sh:1-7]()

## 3. Expert Configuration Generation

Using the expert scores, the system generates a configuration file that specifies which experts should be fine-tuned and which should remain frozen.

### Purpose
- Convert expert scores into actionable training configuration
- Specify which experts to train for a given task
- Optimize computational resources by focusing on relevant experts

### Implementation
Expert configuration generation is implemented in `scripts/expert/generate_expert_config.py`. This script takes expert scores as input and produces a JSON configuration file that will guide the training process.

```mermaid
flowchart LR
    A["generate_expert_config.py"] --> B["Load Expert Scores"]
    B --> C["Apply Scoring Function"]
    C --> D["Select Top Experts"]
    D --> E["Generate Configuration JSON"]
    
    subgraph "Configuration Parameters"
        F1["eval_datasets"]
        F2["expert_scores_dir"]
        F3["score_function"]
        F4["top_p"]
        F5["train_shared_experts (optional)"]
        F6["train_non_expert_modules (optional)"]
    end
    
    F1 --> B
    F2 --> B
    F3 --> C
    F4 --> D
    F5 -.optional.-> E
    F6 -.optional.-> E
```

### Command Example
```bash
python scripts/expert/generate_expert_config.py \
    --eval_datasets=intent,summary,law,translation \
    --expert_scores_dir=results/expert_scores \
    --output_dir=results/expert_configs \
    --score_function=token \
    --top_p=0.2
```

Sources: [README.md:68-77](), [scripts/eval_expert.sh:9-17]()

## 4. Specialized Training

The final step is to train the model using the generated expert configuration, where only the specified experts are updated during fine-tuning.

### Purpose
- Fine-tune only task-relevant experts
- Maintain performance on unrelated tasks
- Reduce computational requirements

### Implementation Options
ESFT provides two training scripts:
1. `train.py` - Standard training for smaller models or single-GPU setups
2. `train_ep.py` - Expert parallelism training optimized for multi-GPU environments

```mermaid
flowchart TD
    A["Training"] --> B["Standard Training (train.py)"]
    A --> C["Expert Parallelism (train_ep.py)"]
    
    B --> D["Single Process Training"]
    C --> E["Distributed Expert Training"]
    
    subgraph "Common Parameters"
        F1["base_model_path"]
        F2["expert_config"]
        F3["train_dataset"]
        F4["train_config"]
        F5["output_dir"]
    end
    
    F1 --> B
    F1 --> C
    F2 --> B
    F2 --> C
    F3 --> B
    F3 --> C
    F4 --> B
    F4 --> C
    F5 --> B
    F5 --> C
    
    subgraph "Expert Parallelism Details"
        G1["torchrun --nproc-per-node=N"]
        G2["Experts Distributed Across GPUs"]
        G3["Synchronized Gradient Updates"]
    end
    
    G1 --> C
    G2 --> E
    G3 --> E
```

### Command Examples

#### Standard Training
```bash
python train.py \
    --base_model_path=deepseek-ai/ESFT-vanilla-lite \
    --expert_config=results/expert_configs/translation.json \
    --train_dataset=translation \
    --train_config=configs/base.yaml \
    --output_dir=results/checkpoints/translation
```

#### Expert Parallelism Training
```bash
torchrun --nproc-per-node=8 train_ep.py \
    --base_model_path=deepseek-ai/ESFT-vanilla-lite \
    --expert_config=results/expert_configs/translation.json \
    --train_dataset=translation \
    --train_config=configs/base.yaml \
    --output_dir=results/checkpoints/translation
```

Sources: [README.md:79-97](), [scripts/train.sh:1-12](), [scripts/train_ep.sh:1-11]()

## Complete End-to-End Workflow Example

Below is a sequence diagram illustrating a complete end-to-end workflow using the ESFT system:

```mermaid
sequenceDiagram
    participant User
    participant Eval as eval_multigpu.py
    participant ExpertScore as get_expert_scores.py
    participant Config as generate_expert_config.py
    participant Training as train.py/train_ep.py
    
    User->>Eval: Evaluate model on task dataset
    Note over Eval: Processes evaluation dataset using base model
    Eval-->>User: Returns evaluation results
    
    User->>ExpertScore: Calculate expert scores for task
    Note over ExpertScore: Analyzes which experts activate for task data
    ExpertScore-->>User: Returns expert relevance scores
    
    User->>Config: Generate expert configuration
    Note over Config: Creates JSON config specifying which experts to train
    Config-->>User: Returns expert_config.json
    
    User->>Training: Fine-tune with selected experts
    Note over Training: Updates only task-relevant experts
    Training-->>User: Returns fine-tuned model
    
    Note over User,Training: Final model maintains performance on other tasks while improving on target task
```

### Sample Script for Complete Workflow

Here's how you might execute a complete ESFT workflow for a translation task:

1. **Evaluation**
```bash
# Evaluate base model
python eval_multigpu.py \
    --eval_dataset=translation \
    --base_model_path=deepseek-ai/ESFT-vanilla-lite \
    --output_path=results/completions/translation.jsonl
```

2. **Expert Scoring**
```bash
# Generate expert scores
python scripts/expert/get_expert_scores.py \
    --eval_dataset=translation \
    --base_model_path=deepseek-ai/ESFT-vanilla-lite \
    --output_dir=results/expert_scores/translation \
    --n_sample_tokens=131072
```

3. **Configuration Generation**
```bash
# Generate expert configuration
python scripts/expert/generate_expert_config.py \
    --eval_datasets=translation \
    --expert_scores_dir=results/expert_scores \
    --output_dir=results/expert_configs \
    --score_function=token \
    --top_p=0.2
```

4. **Training**
```bash
# Train with selected experts
torchrun --nproc-per-node=8 train_ep.py \
    --base_model_path=deepseek-ai/ESFT-vanilla-lite \
    --expert_config=results/expert_configs/translation.json \
    --train_dataset=translation \
    --train_config=configs/base.yaml \
    --output_dir=results/checkpoints/translation
```

5. **Final Evaluation**
```bash
# Evaluate fine-tuned model
python eval_multigpu.py \
    --eval_dataset=translation \
    --base_model_path=results/checkpoints/translation \
    --output_path=results/completions/translation_finetuned.jsonl
```

Sources: [README.md:40-97](), [scripts/eval_expert.sh:1-17](), [scripts/train.sh:1-12](), [scripts/train_ep.sh:1-11]()

## Data Flow Summary

This diagram represents the data flow through the ESFT workflow system, showing how outputs from each step serve as inputs to subsequent steps:

```mermaid
flowchart LR
    A["Base MoE Model"] --> B["eval_multigpu.py"]
    B --> |"Evaluation Results"| C["get_expert_scores.py"]
    C --> |"Expert Scores"| D["generate_expert_config.py"]
    D --> |"expert_config.json"| E["train.py/train_ep.py"]
    E --> F["Fine-tuned Model"]
    
    G1["Evaluation Dataset"] --> B
    G2["Base Model Path"] --> B
    G2 --> E
    G3["Training Dataset"] --> E
    G4["configs/base.yaml"] --> E
    
    B --> H1["results/completions/*.jsonl"]
    C --> H2["results/expert_scores/"]
    D --> H3["results/expert_configs/*.json"]
    E --> H4["results/checkpoints/"]
```

The ESFT workflow demonstrates how targeted expert specialization can achieve efficient fine-tuning for sparse architectural models, resulting in improved task performance while minimizing computational resources and preventing performance degradation on unrelated tasks.

Sources: [README.md:10-97]()

---

# Page: Expert Evaluation System

# Expert Evaluation System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [eval_multigpu.py](eval_multigpu.py)
- [scripts/eval_expert.sh](scripts/eval_expert.sh)

</details>



## Purpose and Scope

The Expert Evaluation System is a core component of the ESFT (Expert-Specialized Fine-Tuning) framework that enables efficient customization of MoE (Mixture-of-Experts) language models. This system is responsible for evaluating expert performance, calculating expert relevance scores for specific tasks, and generating optimal expert configurations for fine-tuning.

This document covers the architecture, workflow, and implementation details of the Expert Evaluation System. For information about the training process that uses these expert configurations, see [Training System](#3).

## System Overview

The Expert Evaluation System consists of three main components that work together to determine which experts in a MoE model are most relevant for specific tasks:

```mermaid
flowchart TD
    A["Model Evaluation"] --> B["Expert Scoring"]
    B --> C["Expert Configuration Generation"]
    
    subgraph "Inputs"
        D1["Base MoE Model"]
        D2["Evaluation Datasets"]
    end
    
    subgraph "Outputs"
        E1["Expert Scores"]
        E2["Expert Configuration JSON"]
    end
    
    D1 --> A
    D2 --> A
    B --> E1
    C --> E2
```

Sources: [eval_multigpu.py](), [scripts/eval_expert.sh]()

## Key Components

### 1. Model Evaluation

The model evaluation component assesses the base MoE model's performance on specific datasets. It uses multi-GPU parallel processing to efficiently evaluate models on various benchmark tasks.

```mermaid
flowchart LR
    A["eval_multigpu.py"] --> B["Load Base Model"]
    B --> C["Add Adapter (if specified)"]
    C --> D["Multi-GPU Evaluation"]
    D --> E["Benchmark Tasks"]
    E --> F["Evaluation Results"]
    
    subgraph "Benchmark Tasks"
        G1["Intent Classification"]
        G2["Summarization"]
        G3["Legal Analysis"]
        G4["Translation"]
    end
    
    E --- G1
    E --- G2
    E --- G3
    E --- G4
```

The evaluation process leverages a device mapping strategy to distribute model layers across multiple GPUs efficiently. The framework supports various benchmark tasks through specialized evaluator classes.

Sources: [eval_multigpu.py:30-64]()

### 2. Expert Scoring

The expert scoring component analyzes how each expert in the MoE model contributes to performance on specific tasks. It calculates relevance scores that indicate which experts are most important for each task.

```mermaid
flowchart TD
    A["get_expert_scores.py"] --> B["Process Model"]
    B --> C["Sample Tokens"]
    C --> D["Calculate Router Scores"]
    D --> E["Compute Expert Relevance"]
    E --> F["Save Expert Scores"]
    
    C --"n_sample_tokens"--> D
    
    subgraph "Input Parameters"
        G1["Base Model Path"]
        G2["Evaluation Dataset"]
        G3["Number of Sample Tokens"]
    end
    
    G1 --> A
    G2 --> A
    G3 --> A
```

The expert scoring system processes a specific number of tokens (configurable via the `n_sample_tokens` parameter) to gather statistically significant data on expert utilization patterns.

Sources: [scripts/eval_expert.sh:1-8]()

### 3. Expert Configuration Generation

The expert configuration component takes the expert scores as input and generates a configuration file that specifies which experts should be trained and which should be frozen during the fine-tuning process.

```mermaid
flowchart TD
    A["generate_expert_config.py"] --> B["Load Expert Scores"]
    B --> C["Apply Scoring Function"]
    C --> D["Select Top Experts"]
    D --> E["Generate Configuration"]
    E --> F["Save Expert Config JSON"]
    
    subgraph "Configuration Options"
        G1["Score Function (token)"]
        G2["Top Percentage (top_p)"]
        G3["Train Shared Experts (optional)"]
        G4["Train Non-Expert Modules (optional)"]
    end
    
    G1 --> C
    G2 --> D
    G3 --> E
    G4 --> E
```

The configuration generation process offers several customization options:
- `score_function`: Method for scoring experts (default: token)
- `top_p`: Percentage of top-scoring experts to select
- Optional flags to include shared experts or non-expert modules in training

Sources: [scripts/eval_expert.sh:9-16]()

## Workflow

The complete workflow of the Expert Evaluation System demonstrates how these components interact in sequence:

```mermaid
sequenceDiagram
    participant Model as Base MoE Model
    participant Eval as Model Evaluation
    participant Scorer as Expert Scoring
    participant Config as Configuration Generation
    
    Model->>Eval: Load model for evaluation
    Eval->>Eval: Evaluate on benchmark tasks
    Eval->>Scorer: Provide model and evaluation data
    Scorer->>Scorer: Calculate expert scores
    Scorer->>Config: Provide expert scores
    Config->>Config: Generate expert configuration
    Config-->>Model: Expert configuration JSON
    
    Note over Model,Config: The expert configuration is later used by the Training System
```

The workflow begins with model evaluation, proceeds to expert scoring, and culminates in the generation of an expert configuration that can be used by the Training System to fine-tune the model efficiently.

Sources: [scripts/eval_expert.sh]()

## Implementation Details

### Model Evaluation Implementation

The model evaluation is implemented in `eval_multigpu.py`, which:
1. Loads the base model from a specified path
2. Distributes the model across multiple GPUs
3. Evaluates the model on specific datasets using task-specific evaluators
4. Saves the evaluation results

```python
# Evaluation process overview
evaluator = evaluator_cls(cur_dataset, config)
with torch.no_grad():
    results, metrics = evaluator.evaluate(model, tokenizer)
```

The script supports several task-specific evaluators:
- `IntentEvaluator`: For intent classification tasks
- `SummaryEvaluator`: For summarization tasks
- `LawEvaluator`: For legal analysis tasks
- `TranslationEvaluator`: For translation tasks

Sources: [eval_multigpu.py:30-64]()

### Expert Scoring and Configuration

The expert scoring and configuration process is implemented in two main scripts:

1. `get_expert_scores.py`: Calculates expert relevance scores
   - Processes a configurable number of tokens from the dataset
   - Analyzes router decisions and expert activations
   - Outputs scores for each expert

2. `generate_expert_config.py`: Creates expert configurations
   - Takes expert scores as input
   - Applies a scoring function to rank experts
   - Selects top-performing experts based on the `top_p` parameter
   - Generates a JSON configuration file specifying which experts to train

This configuration file is structured to identify which experts should be trained and which should be frozen during the fine-tuning process.

Sources: [scripts/eval_expert.sh]()

## Usage Example

The Expert Evaluation System can be used through the `eval_expert.sh` script, which orchestrates the entire process:

1. Calculate expert scores:

```bash
python scripts/expert/get_expert_scores.py \
    --eval_dataset=translation \
    --base_model_path=deepseek-ai/ESFT-vanilla-lite \
    --output_dir=results/expert_scores/translation \
    --n_sample_tokens=131072 \
    --world_size=4 \
    --gpus_per_rank=2
```

2. Generate expert configuration:

```bash
python scripts/expert/generate_expert_config.py \
    --eval_datasets=intent,summary,law,translation \
    --expert_scores_dir=results/expert_scores \
    --output_dir=results/expert_configs \
    --score_function=token \
    --top_p=0.2
```

The resulting expert configuration is then used as input to the training process (covered in [Training System](#3)).

Sources: [scripts/eval_expert.sh](), [README.md:54-77]()

## Technical Configuration Parameters

| Parameter | Description | Default | Example |
|-----------|-------------|---------|---------|
| `eval_dataset` | Dataset to evaluate expert performance on | - | translation, intent, summary, law |
| `base_model_path` | Path to the MoE model | - | deepseek-ai/ESFT-vanilla-lite |
| `n_sample_tokens` | Number of tokens to sample for scoring | - | 131072 |
| `world_size` | Number of processes for parallel evaluation | 4 | 4 |
| `gpus_per_rank` | Number of GPUs per process | 2 | 2 |
| `score_function` | Method to score experts | token | token |
| `top_p` | Percentage of top experts to select | - | 0.2 |
| `train_shared_experts` | Whether to train shared experts | False | - |
| `train_non_expert_modules` | Whether to train non-expert modules | False | - |

Sources: [scripts/eval_expert.sh](), [eval_multigpu.py:67-78]()

---

# Page: Expert Scoring

# Expert Scoring

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [scripts/eval_expert.sh](scripts/eval_expert.sh)
- [scripts/expert/get_expert_scores.py](scripts/expert/get_expert_scores.py)

</details>



## Purpose and Scope

Expert Scoring is a critical component of the ESFT (Expert Selection for Fine-Tuning) system that analyzes and quantifies the importance of individual experts in a Mixture-of-Experts (MoE) model for specific tasks or datasets. This document details how expert scores are calculated based on model evaluation, which forms the foundation for selective expert training in ESFT. For information about how these scores are used to generate expert configurations, see [Expert Configuration Generation](#2.2).

## Overview

In an MoE architecture, determining which experts specialize in which types of tasks is essential for efficient fine-tuning. The Expert Scoring system measures the contribution of each expert when processing specific datasets, enabling the subsequent selection of only the most relevant experts for task-specific fine-tuning.

```mermaid
flowchart TD
    A["Base Model with MoE Architecture"] --> B["Expert Evaluation"]
    B --> C["Expert Activation Logging"]
    C --> D["Expert Score Calculation"]
    D --> E["Expert Scores Output"]
    
    subgraph "Multi-GPU Processing"
        B
        C
    end
```

Sources: [scripts/expert/get_expert_scores.py:67-70](), [scripts/eval_expert.sh:1-7]()

## Expert Scoring Process

The expert scoring process involves running inference on a sample of task-specific data and tracking which experts are activated during processing. The system then analyzes these activation patterns to determine the importance of each expert for the specific task.

### Expert Activation Data Collection

The core of expert scoring relies on enabling expert weight logging in the model and then collecting activation data while processing samples:

```mermaid
sequenceDiagram
    participant Main as Main Process
    participant Worker as Worker Processes
    participant Model as MoE Model
    participant Dataset as Task Dataset

    Main->>Model: Enable expert weight logging
    Main->>Dataset: Load and shuffle dataset
    Main->>Worker: Spawn parallel processes
    
    loop For each worker process
        Worker->>Model: Dispatch model partition
        Worker->>Dataset: Get dataset slice
        
        loop Until token limit reached
            Worker->>Model: Process input tokens
            Model-->>Worker: Log expert activations
            Worker->>Worker: Store activation data
        end
    end
    
    Worker-->>Main: Return expert logs
```

Sources: [scripts/expert/get_expert_scores.py:30-52](), [scripts/expert/get_expert_scores.py:67-78]()

## Implementation Details

### Command-Line Interface

Expert scoring is typically executed using the `eval_expert.sh` script, which invokes the Python implementation with specific parameters:

| Parameter | Description | Example Value |
|-----------|-------------|---------------|
| `--eval_dataset` | Dataset to evaluate | translation |
| `--base_model_path` | Path to the base model | deepseek-ai/ESFT-vanilla-lite |
| `--output_dir` | Directory to save results | results/expert_scores/translation |
| `--n_sample_tokens` | Number of tokens to sample | 131072 |
| `--world_size` | Number of parallel processes | 4 |
| `--gpus_per_rank` | GPUs per process | 2 |

Sources: [scripts/eval_expert.sh:1-7]()

### Distributed Evaluation Architecture

The system uses a distributed architecture to efficiently process large models across multiple GPUs:

```mermaid
flowchart TD
    A["Main Process"] --> B["MP.spawn()"]
    B --> C1["Process 0"]
    B --> C2["Process 1"]
    B --> C3["..."]
    B --> C4["Process N-1"]
    
    subgraph "Process 0"
        D1["GPUs 0,1"] --> E1["Model Partition"]
        E1 --> F1["Expert Activation Logs"]
    end
    
    subgraph "Process 1"
        D2["GPUs 2,3"] --> E2["Model Partition"]
        E2 --> F2["Expert Activation Logs"]
    end
    
    subgraph "Process N-1"
        D3["GPUs 2N-2,2N-1"] --> E3["Model Partition"]
        E3 --> F3["Expert Activation Logs"]
    end
```

Sources: [scripts/expert/get_expert_scores.py:13-27](), [scripts/expert/get_expert_scores.py:78]()

### Model Inference and Data Collection

The evaluation process:

1. Loads the base model and enables expert weight logging
2. Distributes the model across GPUs using a device map
3. Processes input samples and collects expert activation information
4. Stores the collected data in the specified output directory

```mermaid
flowchart LR
    A["Input Sample"] --> B["Tokenization"]
    B --> C["Format Input/Target"]
    C --> D["Model Forward Pass"]
    D --> E["Expert Activation Logging"]
    E --> F["Output Expert Logs"]
```

Sources: [scripts/expert/get_expert_scores.py:43-44](), [scripts/expert/get_expert_scores.py:69]()

## Execution Flow

The expert scoring execution flow consists of these main steps:

1. **Initialization**: 
   - Loading the base model
   - Enabling expert weight logging
   - Preparing the dataset

2. **Parallel Processing**:
   - Spawning multiple worker processes
   - Distributing the model across available GPUs
   - Dividing the dataset among workers

3. **Data Collection**:
   - Processing samples until the token limit is reached
   - Collecting expert activation data during inference
   - Storing logs in the output directory

4. **Output**:
   - Expert activation logs organized by process rank
   - These logs will be later processed to calculate final expert scores

Sources: [scripts/expert/get_expert_scores.py:55-78]()

## Expert Activation Data

During inference, when `log_expert_weights = True`, the model tracks which experts are activated for each token and with what weights. This produces data that can be conceptualized as:

| Token | Expert 1 Weight | Expert 2 Weight | ... | Expert N Weight |
|-------|----------------|----------------|-----|----------------|
| Token 1 | 0.75 | 0.25 | ... | 0.0 |
| Token 2 | 0.1 | 0.0 | ... | 0.9 |
| ... | ... | ... | ... | ... |

The collection of this data happens when the model is called with input tokens and labels:

```python
model(input_ids=torch.tensor(input_ids).unsqueeze(0), labels=torch.tensor(target_ids).unsqueeze(0))
```

Sources: [scripts/expert/get_expert_scores.py:44]()

## Technical Implementation

The system uses several key components:

1. **Device Mapping**: The `infer_auto_device_map` function distributes model layers across available GPUs for efficient processing
2. **Multi-Processing**: The `torch.multiprocessing` module (`mp.spawn`) is used to create parallel worker processes
3. **Accelerate Library**: The `dispatch_model` function from the Accelerate library is used to distribute the model across devices
4. **Configuration**: Expert logging is enabled by setting `model.config.log_expert_weights = True`

Sources: [scripts/expert/get_expert_scores.py:13-27](), [scripts/expert/get_expert_scores.py:69](), [scripts/expert/get_expert_scores.py:36-37]()

## Integration with ESFT Workflow

Expert Scoring is a key step in the ESFT workflow, positioned between model evaluation and expert configuration generation:

```mermaid
flowchart LR
    A["Model Evaluation\n(eval_multigpu.py)"] --> B["Expert Scoring\n(get_expert_scores.py)"]
    B --> C["Expert Config Generation\n(generate_expert_config.py)"]
    C --> D["Specialized Training\n(train.py/train_ep.py)"]
    
    E["Task Dataset"] --> B
    B --> F["Expert Scores"]
    F --> C
    C --> G["Expert Configuration JSON"]
    G --> D
```

The expert scores produced by this component are crucial input to the expert configuration generation process, which determines which experts should be fine-tuned for specific tasks.

Sources: [scripts/eval_expert.sh:1-17]()

## Output and Next Steps

The expert scoring process produces activation logs stored in the specified output directory, organized by process rank. These logs are processed in the next step by the `generate_expert_config.py` script, which uses them to determine the importance of each expert for the specific task and generates a configuration for selective expert training.

The organization of output data is:

```
results/expert_scores/translation/
├── rank_0/
│   └── expert_logs.json
├── rank_1/
│   └── expert_logs.json
├── ...
└── rank_N-1/
    └── expert_logs.json
```

After expert scoring is complete, the next step in the ESFT pipeline is to generate expert configurations, which is handled by the Expert Configuration Generation component (see [Expert Configuration Generation](#2.2)).

Sources: [scripts/expert/get_expert_scores.py:37-39](), [scripts/eval_expert.sh:9-17]()

---

# Page: Expert Configuration Generation

# Expert Configuration Generation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [scripts/eval_expert.sh](scripts/eval_expert.sh)
- [scripts/expert/generate_expert_config.py](scripts/expert/generate_expert_config.py)

</details>



## Purpose and Scope

This document describes the expert configuration generation process in the DeepSeek ESFT system. Expert configuration generation is the critical step where the system selects which specific experts in a Mixture-of-Experts (MoE) model should be fine-tuned for a particular task. The output of this process is a configuration file that specifies exactly which experts to train and which to keep frozen during fine-tuning.

For information about how expert scores are calculated prior to configuration generation, see [Expert Scoring](#2.1). For details on how the generated configurations are used during training, see [ESFT Adaptation](#4.2).

## Process Overview

Expert configuration generation involves processing the scores assigned to each expert during the expert scoring phase and creating a configuration file that selects the most relevant experts for a specific task or set of tasks.

```mermaid
flowchart TD
    A["Expert Scores<br>(from expert scoring phase)"] --> B["Summary Generation"]
    B --> C["Expert Selection<br>(based on scoring function & top-p)"]
    C --> D["Configuration File Generation<br>(JSON format)"]
    
    subgraph "Key Parameters"
        E1["score_function: token or gate"]
        E2["top_p: expert selection threshold"]
        E3["train_shared_experts: boolean flag"]
        E4["train_non_expert_modules: boolean flag"]
    end
    
    E1 --> C
    E2 --> C
    E3 --> D
    E4 --> D
```

Sources: [scripts/expert/generate_expert_config.py]()

## Configuration Generation Algorithm

The configuration generation process follows these key steps:

1. **Loading Expert Scores**: The system loads expert scores that were previously calculated during the expert scoring phase.
2. **Score Summarization**: The scores are summarized across all tokens and layers.
3. **Expert Selection**: For each layer, experts are ranked by their scores and selected based on a cumulative probability threshold.
4. **Configuration Generation**: The selected experts are compiled into a JSON configuration.

### Score Summarization

The system processes two types of scores for each expert:
- **Gate scores**: Weighted scores from the MoE gate/router mechanism
- **Token scores**: Simple counts of tokens routed to each expert

```mermaid
flowchart TD
    A["Input Files<br>(Expert Scores by Layer)"] --> B["Parse Scores"]
    B --> C1["Accumulate Gate Scores"]
    B --> C2["Accumulate Token Scores"]
    C1 --> D["Normalize Scores"]
    C2 --> D
    D --> E["Generate Summary JSON"]
    
    subgraph "Score Structure"
        F1["Layer 1: Expert Scores"]
        F2["Layer 2: Expert Scores"]
        F3["..."]
        F4["Layer N: Expert Scores"]
    end
```

Sources: [scripts/expert/generate_expert_config.py:15-40]()

### Expert Selection Algorithm

The expert selection process uses either token scores or gate scores (specified by the `score_function` parameter) to identify the most important experts for each layer:

1. For each layer, experts are sorted by their scores in descending order.
2. Experts are selected in order until their cumulative score exceeds the `top_p` threshold.
3. The selected experts for each layer are recorded in the configuration.

```mermaid
flowchart TD
    A["Sorted Expert Scores"] --> B["Initialize Selection"]
    B --> C{"Current Total >= top_p?"}
    C -->|No| D["Add Next Expert"]
    D --> E["Update Current Total"]
    E --> C
    C -->|Yes| F["Finalize Selected Experts"]
```

Sources: [scripts/expert/generate_expert_config.py:76-87]()

## Configuration Format

The generated expert configuration is a JSON file with the following structure:

```
{
  "experts": {
    "1": [list of expert IDs for layer 1],
    "2": [list of expert IDs for layer 2],
    ...
    "N": [list of expert IDs for layer N]
  },
  "shared_experts": boolean,
  "non_expert_modules": boolean
}
```

Where:
- `experts`: A dictionary mapping layer numbers to lists of expert IDs to be trained
- `shared_experts`: A boolean indicating whether to train shared experts
- `non_expert_modules`: A boolean indicating whether to train non-expert modules

Sources: [scripts/expert/generate_expert_config.py:56-59]()

## Usage

The expert configuration generation is typically run as part of a pipeline, but can also be executed directly using the `generate_expert_config.py` script with appropriate parameters.

### Command-line Usage

```
python scripts/expert/generate_expert_config.py \
    --eval_dataset=<dataset_name> \
    --expert_scores_dir=<path_to_scores> \
    --output_path=<output_json_path> \
    --score_function=<token|gate> \
    --top_p=<threshold> \
    [--train_shared_experts] \
    [--train_non_expert_modules]
```

### Key Parameters

| Parameter | Description | Default |
|-----------|-------------|---------|
| `eval_dataset` | Name of the dataset used for evaluation | (Required) |
| `expert_scores_dir` | Directory containing expert scores | (Required) |
| `output_path` | Path where the config file will be saved | (Required) |
| `score_function` | Which scoring method to use: "token" or "gate" | (Required) |
| `top_p` | Probability threshold for expert selection (0.0-1.0) | (Required) |
| `train_shared_experts` | Whether to train shared experts | False |
| `train_non_expert_modules` | Whether to train non-expert modules | False |

Sources: [scripts/expert/generate_expert_config.py:44-52](), [scripts/eval_expert.sh:9-16]()

## Integration with ESFT Workflow

The expert configuration generation is a critical link in the ESFT workflow, sitting between expert scoring and model training:

```mermaid
flowchart LR
    A["Expert Scoring<br>get_expert_scores.py"] --> B["Expert Configuration<br>generate_expert_config.py"]
    B --> C["Fine-tuning<br>train.py / train_ep.py"]
    
    D["eval_expert.sh"] --> A
    D --> B
    
    E["expert_scores_dir"] --> B
    B --> F["expert_config.json"]
    F --> C
```

Sources: [scripts/eval_expert.sh]()

## Example Workflow

Here's an example of how expert configuration generation is used in a typical workflow:

1. **Calculate Expert Scores**: Run `get_expert_scores.py` on evaluation datasets.
2. **Generate Expert Configuration**: Use `generate_expert_config.py` to create a configuration based on those scores.
   
   ```
   python scripts/expert/generate_expert_config.py \
       --eval_datasets=intent,summary,law,translation \
       --expert_scores_dir=results/expert_scores \
       --output_dir=results/expert_configs \
       --score_function=token \
       --top_p=0.2
   ```

3. **Use Configuration for Training**: Pass the generated configuration to `train.py` or `train_ep.py`.

Sources: [scripts/eval_expert.sh:9-16]()

## Technical Implementation Details

### Layer and Expert Handling

The implementation assumes a model with 27 layers where the first layer is not MoE, resulting in 26 MoE layers (indexed from 1 to 26 in the code). Each MoE layer contains 64 experts.

```mermaid
flowchart TD
    A["DeepseekV2 Model"] --> B["Non-MoE Layer (Layer 0)"]
    A --> C["MoE Layers (1-26)"]
    
    C --> D1["Layer 1: 64 Experts"]
    C --> D2["Layer 2: 64 Experts"]
    C --> D3["..."]
    C --> D4["Layer 26: 64 Experts"]
    
    E["generate_expert_config.py"] --> F["Select Top Experts<br>for Each Layer"]
    F --> G["expert_config.json"]
```

Sources: [scripts/expert/generate_expert_config.py:15-19]()

### Score Processing

The script processes scores from multiple evaluation ranks (distributed evaluation results) to create a comprehensive view of expert performance:

1. For each layer, the system aggregates scores across all evaluation files
2. Both token counts and gate weights are tracked and normalized
3. The final scores are normalized across experts within each layer

Sources: [scripts/expert/generate_expert_config.py:24-37]()

## Hyperparameter Considerations

The two main hyperparameters that control expert selection are:

1. **Score Function (`score_function`)**: Determines whether to use token counts (`token`) or gate weights (`gate`) for ranking experts
2. **Selection Threshold (`top_p`)**: Controls how many experts to select for each layer

Higher `top_p` values select more experts, potentially improving performance but requiring more compute resources during training. Lower values are more computationally efficient but may limit model capabilities.

The example in the codebase uses `top_p=0.2`, meaning experts are selected until their cumulative probability reaches 20%.

Sources: [scripts/eval_expert.sh:14](), [scripts/expert/generate_expert_config.py:82-86]()

---

# Page: Model Evaluation

# Model Evaluation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [eval_multigpu.py](eval_multigpu.py)
- [scripts/eval.sh](scripts/eval.sh)

</details>



## Purpose and Scope

This document details the model evaluation system within the ESFT (Expert Selective Fine-Tuning) framework. Model evaluation is a critical component that measures model performance across specific tasks or datasets, providing metrics that support informed decisions during the expert selection process. The evaluation results directly feed into the expert scoring system (see [Expert Scoring](#2.1)) and drive the expert configuration generation (see [Expert Configuration Generation](#2.2)).

The model evaluation system is designed to efficiently evaluate large language models across multiple GPUs and distributed processes, ensuring that evaluation can be conducted on resource-intensive models in a reasonable timeframe.

## Evaluation Architecture

The model evaluation system employs a multi-GPU, multi-process architecture to efficiently distribute both the model parameters and the evaluation workload.

```mermaid
flowchart TD
    A["eval_multigpu.py Main Process"] --> B1["Process 1"]
    A --> B2["Process 2"]
    A --> B3["Process N"]
    
    B1 --> C1["Device Map\nPartitioned Layers"]
    B2 --> C2["Device Map\nPartitioned Layers"]
    B3 --> C3["Device Map\nPartitioned Layers"]
    
    C1 --> D1["GPUs 0 to gpus_per_rank-1"]
    C2 --> D2["GPUs gpus_per_rank to 2*gpus_per_rank-1"]
    C3 --> D3["GPUs (N-1)*gpus_per_rank to N*gpus_per_rank-1"]
    
    E["Dataset"] --> F["Split Dataset"]
    
    F --> B1
    F --> B2
    F --> B3
    
    B1 --> G1["Evaluation Results"]
    B2 --> G2["Evaluation Results"]
    B3 --> G3["Evaluation Results"]
    
    G1 --> H["Aggregated Results"]
    G2 --> H
    G3 --> H
```

Sources: [eval_multigpu.py:13-27](), [eval_multigpu.py:30-64](), [eval_multigpu.py:91-92]()

### Model Distribution Across GPUs

The model evaluation system uses an intelligent device mapping strategy to distribute model layers across available GPUs:

```mermaid
flowchart LR
    A["Model"] --> B["Device Mapping"]
    
    B --> C1["Device 0:\n- Embedding Layer\n- Layers 0-13"]
    B --> C2["Device 1:\n- Layers 14-26\n- Norm Layer\n- LM Head"]
    
    C1 --> D1["GPU 0"]
    C2 --> D2["GPU 1"]
```

The `infer_auto_device_map` function automatically creates a device map that assigns model components to specific GPU devices based on the provided pipeline parallelism splits:

1. The embedding layer is always assigned to the first GPU
2. Transformer layers are distributed according to specified pipeline splits
3. The normalization layer and language model head are assigned to the last GPU

This allows efficient use of GPU memory and enables evaluation of models that would be too large to fit on a single GPU.

Sources: [eval_multigpu.py:13-27](), [eval_multigpu.py:47-48]()

## Evaluation Process

The evaluation process involves these key steps:

```mermaid
sequenceDiagram
    participant Main as Main Process
    participant Worker as Worker Processes
    participant Model as Model
    participant Dataset as Dataset
    
    Main->>Model: Load base model
    Main->>Model: Add adapter (if specified)
    Main->>Dataset: Load evaluation dataset
    Main->>Worker: Spawn worker processes
    
    loop For each worker process
        Worker->>Dataset: Get dataset shard
        Worker->>Model: Create device map
        Worker->>Model: Dispatch model across GPUs
        
        loop For each example in dataset shard
            Worker->>Model: Perform inference
            Model-->>Worker: Generate output
            Worker->>Worker: Compute metrics
        end
        
        Worker->>Main: Save results to disk
    end
```

Sources: [eval_multigpu.py:30-64](), [eval_multigpu.py:82-92]()

### Dataset Distribution

The evaluation dataset is evenly distributed across worker processes. Each process evaluates a subset of the data:

```
cur_dataset = dataset[rank::args.world_size]
```

This line efficiently implements a strided slice of the dataset, assigning every `world_size`-th example to a process starting from its rank. For example, with 4 processes, process 0 evaluates examples 0, 4, 8..., process 1 evaluates examples 1, 5, 9..., and so on.

Sources: [eval_multigpu.py:49](), [eval_multigpu.py:86]()

## Supported Evaluators

The system supports multiple task-specific evaluators, each designed to evaluate model performance for a specific type of task:

| Evaluator | Task Type | Description |
|-----------|-----------|-------------|
| `IntentEvaluator` | Intent Classification | Evaluates the model's ability to identify user intents from text |
| `SummaryEvaluator` | Text Summarization | Assesses the quality of model-generated summaries |
| `LawEvaluator` | Legal Reasoning | Tests the model's capability for legal reasoning and analysis |
| `TranslationEvaluator` | Language Translation | Evaluates translation quality across languages |

Each evaluator can be selected via the `--eval_dataset` parameter when running the evaluation script. The evaluators implement a common interface with an `evaluate` method that returns both detailed results and aggregated metrics.

Sources: [eval_multigpu.py:36-41](), [eval_multigpu.py:50-52]()

## Configuration and Usage

The evaluation system can be configured using various command-line parameters:

```mermaid
flowchart TD
    A["eval_multigpu.py"] --> B["Command-line Arguments"]
    
    B --> C1["Model Parameters:\n--base_model_path\n--adapter_dir"]
    B --> C2["Evaluation Parameters:\n--eval_dataset\n--max_new_tokens\n--eval_batch_size\n--openai_api_key"]
    B --> C3["Distribution Parameters:\n--world_size\n--gpus_per_rank"]
    B --> C4["Output Parameters:\n--output_path"]
```

### Key Configuration Parameters

- **Model Parameters**:
  - `--base_model_path`: Path to the pre-trained model
  - `--adapter_dir`: Directory containing adapter weights to be applied to the model

- **Evaluation Parameters**:
  - `--eval_dataset`: Specifies which dataset/task to evaluate (e.g., "translation")
  - `--max_new_tokens`: Maximum number of tokens to generate for each prompt
  - `--eval_batch_size`: Batch size for evaluation
  - `--openai_api_key`: API key for OpenAI (used for certain evaluators that require API access)

- **Distribution Parameters**:
  - `--world_size`: Number of processes to distribute evaluation across
  - `--gpus_per_rank`: Number of GPUs to allocate per process

- **Output Parameters**:
  - `--output_path`: Path where evaluation results will be saved

Sources: [eval_multigpu.py:67-76](), [scripts/eval.sh:4-13]()

### Example Usage

A typical evaluation command might look like:

```bash
python eval_multigpu.py \
    --eval_dataset=translation \
    --base_model_path=deepseek-ai/ESFT-vanilla-lite \
    --adapter_dir=all_models/adapters/token \
    --output_path=results/completions/token \
    --max_new_tokens=512 \
    --openai_api_key=YOUR_API_KEY \
    --eval_batch_size=2 \
    --world_size=4 \
    --gpus_per_rank=2
```

This would evaluate the model's translation capabilities using 4 processes, each utilizing 2 GPUs, for a total of 8 GPUs.

Sources: [scripts/eval.sh:4-13]()

## Output Format

The evaluation results are saved as JSON line (jsonl) files, with each line containing an evaluation example and its corresponding score:

```json
{
  "example": {...},  // The example data including input and output
  "score": ...       // The evaluation metric score
}
```

Each process saves its results to a separate file named using the pattern `output_path.rank_{rank}`. These files can later be combined for analysis or used directly as input for the Expert Scoring phase.

Sources: [eval_multigpu.py:53-60]()

## Integration with ESFT Pipeline

The Model Evaluation system plays a crucial role in the overall ESFT pipeline:

```mermaid
flowchart LR
    A["Base Model"] --> B["Model Evaluation\n(eval_multigpu.py)"]
    B --> C["Expert Scoring\n(get_expert_scores.py)"]
    C --> D["Expert Configuration\n(generate_expert_config.py)"]
    D --> E["Training\n(train.py/train_ep.py)"]
    
    F["Evaluation Dataset"] --> B
    G["Adapter (optional)"] --> B
```

The evaluation results provide the foundation for determining which experts in the MoE model are most effective for particular tasks, enabling more efficient and targeted fine-tuning.

Sources: [eval_multigpu.py](), [scripts/eval.sh]()

---

# Page: Training System

# Training System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [train.py](train.py)
- [train_ep.py](train_ep.py)

</details>



## Purpose and Scope

This document provides a comprehensive overview of the ESFT training system, which is responsible for fine-tuning models using the Expert-Specialized Fine-Tuning approach. This system enables efficient customization of Large Language Models (LLMs) with Mixture-of-Experts (MoE) architecture by selectively training only task-relevant experts while keeping others frozen.

The document covers the standard training pipeline, expert parallelism training, data preparation, and the distributed architecture used for efficient multi-GPU training. For information about expert evaluation and scoring, see [Expert Evaluation System](#2).

## Training System Overview

The ESFT training system consists of two main implementations:

1. **Standard Training Pipeline** - A single-process implementation suitable for smaller models or limited GPU resources
2. **Expert Parallelism (EP) Training** - A distributed implementation optimized for multi-GPU training with expert parallelism

Both implementations are built on the Hugging Face Trainer API but differ in how they distribute model components across GPUs and synchronize gradients.

```mermaid
flowchart TD
    A["Input Data"] --> B["Data Preparation"]
    B --> C["Model Initialization"]
    C --> D{"Training Type"}
    D -->|"Standard Pipeline"| E["train.py"]
    D -->|"Expert Parallelism"| F["train_ep.py"]
    E --> G["Single Process Training"]
    F --> H["Distributed Training"]
    H --> I["EP Group Initialization"]
    I --> J["Expert Distribution"]
    J --> K["Gradient Synchronization"]
    G --> L["Model Checkpoints"]
    K --> L
    
    subgraph "Configuration"
        M["base_model_path"]
        N["expert_config.json"]
        O["train_config.yaml"]
    end
    
    M --> C
    N --> C
    O --> E
    O --> F
```

Sources: [train.py:1-117](), [train_ep.py:1-162](), [README.md:79-97]()

## Standard Training Pipeline

The standard training pipeline (`train.py`) is designed for simpler deployment scenarios where expert parallelism is not required. This pipeline:

1. Loads a pre-trained DeepseekV2 model
2. Applies ESFT adaptation based on expert configuration
3. Prepares training data
4. Initializes the Hugging Face Trainer
5. Trains the model with selective expert fine-tuning
6. Saves checkpoints

```mermaid
sequenceDiagram
    participant User as "User"
    participant Train as "train.py"
    participant Data as "Data Preparation"
    participant Model as "DeepseekV2ForCausalLM"
    participant ESFT as "to_esft()"
    participant Trainer as "Trainer"
    
    User->>Train: Run with arguments
    Train->>Data: Load and process dataset
    Train->>Model: Load base model
    Model-->>Train: Return model
    Train->>ESFT: Apply expert configuration
    ESFT->>Model: Selectively freeze experts
    Train->>Trainer: Initialize with model and data
    Trainer->>Model: Train with selective experts
    Trainer-->>Train: Return trained model
    Train->>User: Save model checkpoints
```

### Key Components

- **Model Loading**: Loads the DeepseekV2ForCausalLM model with flash attention
- **ESFT Adaptation**: Applies expert configuration to selectively enable/disable training for specific experts
- **Data Preparation**: Processes training data from JSONL files
- **Training Configuration**: Uses YAML configuration for training parameters
- **Checkpointing**: Saves model state at regular intervals and at the end of training

Sources: [train.py:17-114]()

## Expert Parallelism Training

The expert parallelism training pipeline (`train_ep.py`) is an optimized implementation for distributed training across multiple GPUs. It:

1. Initializes parallel processing groups
2. Distributes experts across GPUs
3. Synchronizes gradients across expert parallelism (EP) and expert data parallelism (EDP) groups
4. Handles custom gradient communication between GPUs

```mermaid
flowchart TD
    A["Input Arguments"] --> B["Initialize Distributed Training"]
    B --> C["Expert Parallel Groups"]
    B --> D["Expert Data Parallel Groups"]
    C --> E["Distribute Model Experts"]
    D --> F["Synchronize Gradients"]
    E --> G["Custom Forward/Backward"]
    G --> F
    F --> H["Model Update"]
    H --> I["Save Checkpoints"]
    
    subgraph "Expert Parallelism Architecture"
        J["EP Group 1: GPUs 0,1"]
        K["EP Group 2: GPUs 2,3"]
        L["EP Group N: GPUs 2N-2,2N-1"]
        
        J <--> K
        K <--> L
        J <--> L
    end
    
    C --> J
    C --> K
    C --> L
```

### Key Components

- **Parallel Group Initialization**: Initializes EP and EDP process groups for distributed training
- **Expert Distribution**: Assigns experts to different GPU groups
- **Custom All-to-All Communication**: Handles cross-GPU communication for expert outputs
- **Gradient Synchronization**: Custom implementation for synchronizing gradients across distributed experts
- **EP Size Configuration**: Controls number of GPUs per expert parallel group

Sources: [train_ep.py:17-159]()

## Data Preparation Pipeline

Both training implementations use the same data preparation approach:

```mermaid
flowchart LR
    A["JSONL Dataset"] --> B["Load Samples"]
    B --> C["Format Inputs & Targets"]
    C --> D["Concatenate Examples"]
    D --> E["Create TensorDataset"]
    E --> F["Split Train/Validation"]
    F --> G["Data Collator"]
    G --> H["Trainer"]
```

The data preparation process involves:

1. Loading JSONL-formatted training data
2. Tokenizing and formatting inputs and targets
3. Optional concatenation of examples to fixed sequence length
4. Creating PyTorch TensorDatasets
5. Splitting into training and validation sets

Sources: [train.py:45-57](), [train_ep.py:53-65]()

## Training Configuration

The training system uses a YAML configuration file to specify training parameters:

| Parameter | Description | Default Value |
|-----------|-------------|---------------|
| seed | Random seed for reproducibility | 42 |
| steps | Maximum training steps | 1000 |
| per_device_batch_size | Batch size per GPU | 4 |
| warmup_steps | Learning rate warmup steps | 100 |
| weight_decay | Weight decay for optimization | 0.01 |
| logging_steps | Steps between logging | 10 |
| save_steps | Steps between checkpoints | 100 |
| eval_steps | Steps between evaluations | 100 |
| gradient_accumulation_steps | Steps for gradient accumulation | 1 |
| learning_rate | Learning rate | 5e-5 |
| optim | Optimizer type | 'adamw_torch' |
| seq_length | Maximum sequence length | 2048 |
| random_concat_ratio | Ratio for random concatenation | 0.5 |
| gradient_checkpointing | Enable gradient checkpointing | true |
| ep_size | Expert parallelism group size | 1 |

Additional expert parallelism parameters are configured through the EP initialization process.

Sources: [train.py:60-85](), [train_ep.py:68-94]()

## Expert Distribution Architecture

The expert parallelism training distributes experts across GPU groups for efficient parallel processing:

```mermaid
graph TD
    subgraph "Process/GPU Distribution"
        A["Process 0: GPU 0,1"]
        B["Process 1: GPU 2,3"]
        C["Process N-1: GPU 2N-2,2N-1"]
    end
    
    subgraph "Expert Group Architecture"
        D["Expert Group 0"] 
        E["Expert Group 1"]
        F["Expert Group N-1"]
        
        D --> G["Expert 0,2,..."]
        E --> H["Expert 1,3,..."]
        F --> I["Expert N-2,N,..."]
    end
    
    A --> D
    B --> E
    C --> F
    
    subgraph "Synchronization"
        J["EP Group: Experts in same position"]
        K["EDP Group: Same Expert Group"]
        
        J --> L["all2all communication"]
        K --> M["gradient synchronization"]
    end
    
    D --> J
    E --> J
    F --> J
    D --> K
    E --> K
    F --> K
```

The expert distribution architecture allows:

1. **Expert Parallelism (EP)**: Distributes different experts across GPU groups
2. **Expert Data Parallelism (EDP)**: Synchronizes gradients for same expert group across processes
3. **Custom All-to-All Communication**: Handles routing between experts during forward/backward pass

Sources: [train_ep.py:49-51](), [train_ep.py:102-121]()

## ESFT Model Adaptation

The adaptation process converts a standard DeepseekV2 model to an ESFT-enabled model:

```mermaid
flowchart LR
    A["DeepseekV2ForCausalLM"] --> B["to_esft()"]
    B --> C["ESFT-enabled Model"]
    
    D["expert_config.json"] --> B
    
    subgraph "ESFT Adaptation"
        E["Identify Experts"]
        F["Apply Selective Freezing"]
        G["Configure Expert Routing"]
        
        E --> F
        F --> G
    end
    
    B --> E
```

The ESFT adaptation selectively enables or disables training for specific experts based on the expert configuration generated during the evaluation phase.

Sources: [train.py:93-94](), [train_ep.py:101-106]()

## Gradient Synchronization

For expert parallelism training, custom gradient synchronization is implemented:

```mermaid
sequenceDiagram
    participant Model as "Model"
    participant Accelerator as "Accelerator"
    participant Backward as "Custom Backward"
    participant AllReduce as "All-Reduce Operation"
    participant EPGroup as "EP Group"
    participant EDPGroup as "EDP Group"
    
    Model->>Accelerator: Forward Pass
    Accelerator->>Backward: Calculate Gradients
    Backward->>AllReduce: Sync Expert Gradients
    AllReduce->>EPGroup: Synchronize within EP
    AllReduce->>EDPGroup: Synchronize within EDP
    EDPGroup->>Model: Apply Synchronized Gradients
```

The custom gradient synchronization:

1. Overrides the default backward method of the accelerator
2. Identifies expert parameters requiring synchronization
3. Performs all-reduce operations across EDP groups
4. Ensures consistent gradient updates across distributed experts

Sources: [train_ep.py:132-142]()

## Checkpointing and Model Saving

Both training implementations implement model checkpointing with different approaches for distributed training:

### Standard Training
- Saves complete model and tokenizer at regular intervals
- Supports resuming from checkpoints
- Stores best model based on evaluation loss

### Expert Parallelism Training
- Coordinates checkpoint saving across processes
- Only process 0 (or processes < `ep_size`) save their portion of the model
- Handles proper resumption from distributed checkpoints

Sources: [train.py:105-112](), [train_ep.py:145-156]()

---

# Page: Standard Training Pipeline

# Standard Training Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [configs/base.yaml](configs/base.yaml)
- [scripts/train.sh](scripts/train.sh)
- [train.py](train.py)

</details>



## Purpose and Scope

This document describes the standard training pipeline in DeepSeek ESFT, which implements the core functionality for fine-tuning large language models using Expert Selection for Fine-Tuning (ESFT). The standard training pipeline processes a pre-trained model and applies expert selection based on a provided expert configuration to efficiently fine-tune the model on specific tasks.

This page focuses on the non-parallelized training implementation. For the expert parallelism training approach, which distributes experts across multiple GPUs, see [Expert Parallelism Training](#3.2).

## Pipeline Overview

The standard training pipeline takes a base model, expert configuration, training dataset, and training configuration as inputs and produces a fine-tuned model optimized for specific tasks.

```mermaid
flowchart LR
    A["Base Model"] --> B["Load Model"]
    C["Expert Config"] --> D["Apply ESFT"]
    E["Training Data"] --> F["Prepare Dataset"]
    G["Train Config"] --> H["Setup Training Args"]
    
    B --> D
    D --> I["Training Loop"]
    F --> I
    H --> I
    
    I --> J["Fine-tuned Model"]
    
    subgraph "train.py"
        B
        D
        F
        H
        I
    end
```

Sources: [train.py:19-115]()

## Training Process Implementation

The standard training pipeline is implemented in `train.py` and follows these key steps:

### 1. Initialization and Configuration

The process begins by parsing command-line arguments, loading configurations from files, and setting up the environment:

```mermaid
flowchart TD
    A["Parse Arguments"] --> B["Load Expert Config"]
    A --> C["Load Train Config"]
    B --> D["Set Up Environment"]
    C --> D
    D --> E["Set Random Seeds"]
    E --> F["Initialize W&B (optional)"]
```

Sources: [train.py:19-43]()

### 2. Data Preparation

The pipeline then loads and prepares the training data:

```mermaid
flowchart TD
    A["Load Tokenizer"] --> B["Load Raw Samples"]
    B --> C["Format Inputs & Targets"]
    C --> D["Create Input Buffers"]
    D --> E["Concatenate Examples"]
    E --> F["Create TensorDataset"]
    F --> G["Split into Train/Validation"]
```

Sources: [train.py:45-57]()

### 3. Model Initialization and Training Setup

Next, the pipeline initializes the model and training components:

```mermaid
flowchart TD
    A["Load Base Model"] --> B["Apply ESFT Configuration"]
    C["Create Training Arguments"] --> D["Create Data Collator"]
    B --> E["Initialize Trainer"]
    D --> E
    C --> E
```

Sources: [train.py:59-103]()

### 4. Training and Saving

Finally, the pipeline runs the training loop and saves the results:

```mermaid
flowchart TD
    A["Check for Existing Checkpoints"] --> B{"Checkpoints Exist?"}
    B -->|"Yes"| C["Resume Training"]
    B -->|"No"| D["Start New Training"]
    C --> E["Save Model and Tokenizer"]
    D --> E
```

Sources: [train.py:104-115]()

## Key Components

### Command-Line Interface

The standard training pipeline accepts several command-line arguments:

| Argument | Description |
|----------|-------------|
| `--base_model_path` | Path to the base model to fine-tune |
| `--expert_config` | Path to the expert configuration JSON file |
| `--train_dataset` | Name of the training dataset to use |
| `--output_dir` | Directory to save checkpoints and results |
| `--train_config` | Path to the training configuration YAML file |
| `--wandb_api_key` | (Optional) API key for Weights & Biases logging |

Sources: [train.py:19-28](), [scripts/train.sh:7-12]()

### Training Configuration

The standard training pipeline uses a YAML configuration file that defines various training parameters:

| Parameter Category | Key Parameters |
|------------|-------------|
| Model Settings | `seq_length` |
| Data Settings | `per_device_batch_size`, `n_device`, `random_concat_ratio` |
| Optimization | `optim`, `learning_rate`, `weight_decay`, `adam_beta1`, `adam_beta2` |
| Training Control | `steps`, `warmup_steps`, `gradient_accumulation_steps`, `max_grad_norm` |
| Logging & Checkpointing | `logging_steps`, `save_steps`, `eval_steps` |
| Performance | `gradient_checkpointing` |

Sources: [configs/base.yaml:1-31]()

### ESFT Adaptation

The standard training pipeline applies the ESFT technique to the base model:

```mermaid
flowchart LR
    A["Base DeepseekV2 Model"] --> B["to_esft()"]
    C["Expert Configuration"] --> B
    B --> D["ESFT-adapted Model"]
    
    subgraph "Model Adaptation"
        E["Identify Experts"] --> F["Selectively Enable Experts"]
        F --> G["Freeze Non-selected Experts"]
    end
    
    B -.-> E
```

Sources: [train.py:93-94]()

## Data Processing

The standard training pipeline processes input data through several steps:

```mermaid
flowchart TD
    A["Raw JSON Samples"] --> B["Format Messages"]
    B --> C["Create Input IDs & Target IDs"]
    C --> D["Create Input Buffer"]
    D --> E["Concatenate & Pad Examples"]
    E --> F["Create TensorDataset"]
    F --> G["Split into Train/Validation Sets"]
```

Sources: [train.py:45-57]()

### Data Formatting

The pipeline formats conversation data into input IDs and target IDs using the following process:

1. Load samples from a JSONL file
2. Process each instance to create input and target sequences
3. Add sequences to a buffer
4. Concatenate examples to the desired sequence length
5. Create a TensorDataset with input_ids and labels
6. Split into training and validation sets

Sources: [train.py:45-57]()

## Training Process Details

### Trainer Initialization

The pipeline uses the Hugging Face `Trainer` class with the following configuration:

```mermaid
flowchart TD
    A["DeepseekV2ForCausalLM"] --> B["Trainer"]
    C["TrainingArguments"] --> B
    D["Training Dataset"] --> B
    E["Validation Dataset"] --> B
    F["Data Collator"] --> B
```

Sources: [train.py:97-103]()

### Training Arguments

The pipeline configures the `TrainingArguments` with parameters from the training configuration:

| Argument | Source |
|----------|--------|
| `output_dir` | Command-line argument |
| `max_steps` | Training config |
| `per_device_train_batch_size` | Training config |
| `per_device_eval_batch_size` | Training config |
| `learning_rate` | Training config |
| `weight_decay` | Training config |
| `gradient_accumulation_steps` | Training config |
| `bf16` | Set to `True` |
| `optim` | Training config |

Sources: [train.py:60-85]()

## Running the Pipeline

To run the standard training pipeline, use the `train.sh` script:

```
./scripts/train.sh
```

Alternatively, you can run the `train.py` script directly with the required arguments:

```
python train.py \
    --base_model_path=<path_to_base_model> \
    --expert_config=<path_to_expert_config> \
    --train_dataset=<dataset_name> \
    --train_config=<path_to_train_config> \
    --output_dir=<output_directory>
```

Sources: [scripts/train.sh:7-12]()

## Example Workflow

```mermaid
sequenceDiagram
    participant User
    participant TrainSh as "train.sh"
    participant TrainPy as "train.py"
    participant Model as "DeepseekV2ForCausalLM"
    participant Data as "Dataset Preparation"
    participant Trainer as "HF Trainer"
    
    User->>TrainSh: Run script with parameters
    TrainSh->>TrainPy: Call with arguments
    TrainPy->>TrainPy: Parse arguments & load configs
    TrainPy->>Data: Prepare training data
    TrainPy->>Model: Load base model
    TrainPy->>Model: Apply ESFT adaptation
    TrainPy->>Trainer: Initialize with model & data
    TrainPy->>Trainer: Start training
    
    Trainer->>Model: Forward & backward passes
    Trainer->>Trainer: Update model parameters
    Trainer->>Trainer: Evaluate & save checkpoints
    
    TrainPy->>TrainPy: Save final model & tokenizer
    TrainPy->>User: Return fine-tuned model
```

Sources: [train.py:19-115](), [scripts/train.sh:7-12]()

---

# Page: Expert Parallelism Training

# Expert Parallelism Training

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [scripts/train_ep.sh](scripts/train_ep.sh)
- [train_ep.py](train_ep.py)

</details>



## Purpose and Scope

This document explains the Expert Parallelism (EP) training system in DeepSeek ESFT, which enables efficient distributed training of large language models with Mixture of Experts (MoE) architectures. Expert Parallelism distributes experts across multiple GPUs to accelerate training and reduce memory requirements per device. For information about standard training without expert parallelism, see [Standard Training Pipeline](#3.1). For training configuration details, see [Training Configuration](#3.3).

## Overview of Expert Parallelism

Expert Parallelism is a specialized approach for training MoE models that distributes experts across multiple GPUs. This technique allows for efficient scaling of model training by parallelizing the expert computation, which is particularly valuable for the DeepseekV2 model's MoE layers.

```mermaid
flowchart TD
    subgraph "Expert Parallelism Overview"
        A["train_ep.py"] --> B["Initialize Parallel Groups"]
        B --> C["Load & Configure Model"]
        C --> D["Distribute Experts Across GPUs"]
        D --> E["Custom Gradient Synchronization"]
        E --> F["Training Loop"]
        F --> G["Checkpoint Saving"]
    end
```

Sources: [train_ep.py:22-161]()

## Parallel Groups Initialization

Expert Parallelism uses two types of parallel groups to organize distributed training:

1. **Expert Parallel (EP) Groups**: Distribute experts across GPUs
2. **Expert Data Parallel (EDP) Groups**: Allow data parallelism within each expert group

```mermaid
flowchart LR
    subgraph "Parallel Groups"
        A["World Size (Total GPUs)"] --> B["Expert Parallel (EP) Size"]
        A --> C["Expert Data Parallel (EDP) Size = World Size / EP Size"]
        
        subgraph "EP Group 0"
            D0["GPU 0"] --- D1["GPU 1"]
        end
        
        subgraph "EP Group 1"
            E0["GPU 2"] --- E1["GPU 3"]
        end
        
        subgraph "EDP Group 0"
            D0 --- E0
        end
        
        subgraph "EDP Group 1"
            D1 --- E1
        end
    end
```

The system initializes these parallel groups using the `init_parallel_groups` function, which sets up the necessary communication channels between GPUs. The EP size is configurable and determines how many GPUs will participate in each expert parallel group.

Sources: [train_ep.py:49-51]()

## Model Initialization and Configuration

### Loading the Base Model

The training process begins by loading the DeepseekV2 model and configuring it for expert parallelism:

```mermaid
flowchart TD
    A["Load DeepseekV2ForCausalLM"] --> B["Configure with EP Size"]
    B --> C["Apply ESFT Configuration"]
    C --> D["Prepare Expert Parameters"]
    D --> E["Configure MoE Layers with EP Groups"]
```

The model is loaded with expert parallelism configurations, including the EP size and attention implementation. The `to_esft` function applies the expert configuration that determines which experts are trainable.

Sources: [train_ep.py:102-105]()

### Expert Parameter Management

Expert parameters require special handling in distributed training:

1. Parameters with `.expert` in their name are excluded from DDP's automatic synchronization
2. A dummy parameter is added to prevent DDP from having no trainable parameters
3. Each MoE layer is configured with the expert parallel group for communication

```mermaid
flowchart TD
    A["Identify Expert Parameters"] --> B["Exclude from DDP Auto-Sync"]
    B --> C["Add Dummy Parameter"]
    C --> D["Configure MoE Layers with EP Group"]
```

Sources: [train_ep.py:104-114]()

## Custom Gradient Synchronization

Expert Parallelism requires custom gradient synchronization logic to ensure proper training across distributed experts:

```mermaid
flowchart TD
    A["Training Step"] --> B["Forward Pass"]
    B --> C["Backward Pass (Custom)"]
    C --> D["Standard Gradient Handling"]
    C --> E["Expert Parameter Gradient Handling"]
    E --> F["All-Reduce Gradient Across EDP Group"]
```

The custom backward method overrides the accelerator's backward function to:

1. Call the original backward function
2. Perform gradient synchronization for expert parameters across the EDP group
3. Use `ReduceOp.AVG` to average the gradients

This ensures that expert parameters are properly updated based on gradients from all GPUs in the corresponding EDP group.

Sources: [train_ep.py:131-142]()

## Forward Pass Customization

For models with expert parallelism (EP size > 1), the system enforces consistent all-to-all operations during backward passes:

```mermaid
flowchart TD
    A["Check EP Size > 1"] --> B["Find Minimum Layer with Active Experts"]
    B --> C["Customize Forward Function"]
    C --> D["Ensure Consistent Gradient Flow"]
```

This customization ensures that the all-to-all communication pattern remains consistent during training, which is important for numerical stability and convergence.

Sources: [train_ep.py:114-120]()

## Training Process

The Expert Parallelism training process uses the Hugging Face Trainer API with custom configurations:

```mermaid
flowchart TD
    A["Initialize Trainer"] --> B["Configure Data Collator"]
    B --> C["Apply Custom Backward Function"]
    C --> D["Start/Resume Training"]
    D --> E["Save Checkpoints"]
    
    subgraph "Checkpoint Saving"
        F["Rank 0 (Save Model & Tokenizer)"]
        G["Ranks 1 to EP-1 (Save Model Only)"]
    end
    
    E --> F
    E --> G
```

The training process supports resuming from checkpoints and implements a distributed checkpoint saving strategy where:
- Rank 0 saves both the model and tokenizer
- Other ranks within the EP size save only the model

Sources: [train_ep.py:123-157]()

## Expert Parallelism vs. Standard Training

This table highlights the key differences between Expert Parallelism training and standard training:

| Feature | Expert Parallelism Training | Standard Training |
|---------|---------------------------|------------------|
| Main Implementation | `train_ep.py` | `train.py` |
| Script | `scripts/train_ep.sh` | `scripts/train.sh` |
| Parallelism Strategy | Distributes experts across GPUs | Standard data parallelism |
| Gradient Synchronization | Custom handling for expert parameters | Standard DDP synchronization |
| Memory Efficiency | Higher (experts distributed) | Lower (all experts on each GPU) |
| Communication Pattern | All-to-all for expert routing | Standard all-reduce |
| Checkpoint Saving | Distributed across ranks | Standard single-process saving |

Sources: [train_ep.py:22-161](), [scripts/train_ep.sh:1-11]()

## Practical Usage

Here's how to use Expert Parallelism training with the command-line interface:

```mermaid
flowchart LR
    A["Prepare Expert Config"] --> B["Prepare Training Dataset"]
    B --> C["Configure Training Parameters"]
    C --> D["Run train_ep.sh Script"]
```

The `train_ep.sh` script launches the training process with Torch's distributed runtime (`torchrun`), specifying:
- The number of processes per node
- Base model path
- Expert configuration file
- Training dataset
- Training configuration file
- Output directory for checkpoints

Sources: [scripts/train_ep.sh:1-11]()

## Example Command

```bash
torchrun --nproc-per-node=8 train_ep.py \
    --base_model_path=deepseek-ai/esft-vanilla-lite \
    --expert_config=results/expert_configs/translation.json \
    --train_dataset=translation \
    --train_config=configs/base.yaml \
    --output_dir=results/checkpoints/test/eval_translation
```

This command launches Expert Parallelism training across 8 GPUs for a translation task, using a pre-configured expert selection.

Sources: [scripts/train_ep.sh:4-11]()

## Code Architecture and Data Flow

The following diagram shows the detailed code architecture and data flow in the Expert Parallelism training system:

```mermaid
flowchart TD
    subgraph "Command Line Interface"
        A["scripts/train_ep.sh"] --> B["train_ep.py"]
    end
    
    subgraph "Initialization Phase"
        B --> C["Parse Arguments"]
        C --> D["Load Expert Config"]
        D --> E["Load Training Config"]
        E --> F["init_parallel_groups()"]
        F --> G["Load Tokenizer & Dataset"]
    end
    
    subgraph "Model Setup"
        G --> H["DeepseekV2ForCausalLM.from_pretrained()"]
        H --> I["to_esft() Function"]
        I --> J["Configure MoE Layers with EP Groups"]
    end
    
    subgraph "Training Setup"
        J --> K["TrainingArguments Configuration"]
        K --> L["Initialize Trainer"]
        L --> M["Custom Backward Function"]
    end
    
    subgraph "Training Loop"
        M --> N["trainer.train()"]
        N --> O["Forward Pass"]
        O --> P["Custom Backward Pass"]
        P --> Q["Gradient Synchronization"]
        Q --> R["Model Update"]
        R --> S["Checkpoint Saving"]
    end
```

Sources: [train_ep.py:22-161]()

---

# Page: Training Configuration

# Training Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [configs/base.yaml](configs/base.yaml)
- [scripts/train.sh](scripts/train.sh)
- [scripts/train_ep.sh](scripts/train_ep.sh)

</details>



This page documents the training configuration options for the ESFT (Expert Selection for Fine-Tuning) system. It explains the configuration file structure, available options, and how they affect the training process. For information about the standard training pipeline, see [Standard Training Pipeline](#3.1). For expert parallelism training, see [Expert Parallelism Training](#3.2).

## Configuration Overview

The ESFT system uses YAML configuration files to specify training parameters. These files control various aspects of the training process, including:

- Model settings (sequence length)
- Data settings (batch size, number of devices)
- Training hyperparameters (optimizer, learning rate, steps)
- Evaluation and checkpointing frequency
- Expert parallelism settings

```mermaid
flowchart TD
    A["Training Configuration File (base.yaml)"] --> B["train.py / train_ep.py"]
    B --> C["Training Process"]
    
    subgraph "Configuration Categories"
        D1["Model Settings"]
        D2["Data Settings"]
        D3["Training Settings"] 
        D4["Evaluation Settings"]
        D5["Additional Settings"]
    end
    
    A --> D1
    A --> D2
    A --> D3
    A --> D4
    A --> D5
```

**Diagram: Training Configuration Flow**

Sources: [configs/base.yaml:1-31](), [scripts/train.sh:7-12](), [scripts/train_ep.sh:6-11]()

## Configuration File Structure

The default configuration file is located at `configs/base.yaml`. The configuration is organized into several sections:

### 1. General Settings

```yaml
seed: 5934875
```

The `seed` parameter sets the random seed for reproducibility.

### 2. Model Settings

```yaml
seq_length: 4096  # Maximum sequence length
```

The `seq_length` parameter defines the maximum sequence length for input processing.

### 3. Data Settings

```yaml
per_device_batch_size: 1
n_device: 8  # Number of devices
```

These parameters control the batch size per device and the number of devices to use for training.

### 4. Training Settings

```yaml
optim: adamw_torch_fused
steps: 500  # Number of training steps
learning_rate: 0.00001  # Learning rate
weight_decay: 0.1  # Weight decay for optimizer
warmup_steps: 0  # Number of warmup steps for learning rate scheduler
logging_steps: 10  # Log every X steps
adam_beta1: 0.9
adam_beta2: 0.95
random_concat_ratio: 0.2  # Ratio of random concatenation
```

These parameters define the optimizer settings, learning rate, training steps, and other training hyperparameters.

### 5. Evaluation Settings

```yaml
eval_steps: 100  # Evaluate every X steps
save_steps: 100  # Save model every X steps
```

These parameters control how frequently the model is evaluated and saved during training.

### 6. Additional Settings

```yaml
gradient_checkpointing: true
gradient_accumulation_steps: 16  # Number of updates steps to accumulate before performing a backward/update pass
max_grad_norm: 1.0  # Max gradient norm for gradient clipping
ep_size: 2
```

These parameters configure gradient accumulation, gradient clipping, and expert parallelism settings.

Sources: [configs/base.yaml:1-31]()

## Training Configuration in Action

The training configuration file is passed to the training scripts via the `--train_config` parameter:

```bash
# Standard training script (train.sh)
python train.py \
    --base_model_path=${base_model_path} \
    --expert_config=results/expert_configs/translation.json \
    --train_dataset=translation \
    --train_config=configs/base.yaml \
    --output_dir=results/checkpoints/${exp_name}
    
# Expert parallelism training script (train_ep.sh)
torchrun --nproc-per-node=8 train_ep.py \
    --base_model_path=${base_model_path} \
    --expert_config=results/expert_configs/translation.json \
    --train_dataset=translation \
    --train_config=configs/base.yaml \
    --output_dir=results/checkpoints/${exp_name}
```

```mermaid
flowchart LR
    A1["train.sh"] --> B1["train.py"]
    A2["train_ep.sh"] --> B2["train_ep.py"]
    
    C["configs/base.yaml"] --> B1
    C --> B2
    
    D["expert_config.json"] --> B1
    D --> B2
    
    B1 --> E1["Standard Training"]
    B2 --> E2["Expert Parallelism Training"]
    
    subgraph "Configuration Parameters"
        F1["--base_model_path"]
        F2["--expert_config"] 
        F3["--train_dataset"]
        F4["--train_config"]
        F5["--output_dir"]
    end
```

**Diagram: Training Script Configuration Flow**

Sources: [scripts/train.sh:7-12](), [scripts/train_ep.sh:6-11]()

## Key Configuration Parameters and Their Effects

| Parameter | Description | Default Value | Impact on Training |
|-----------|-------------|---------------|-------------------|
| `seed` | Random seed for reproducibility | 5934875 | Ensures consistent results across training runs |
| `seq_length` | Maximum sequence length | 4096 | Affects memory usage and model's context window |
| `per_device_batch_size` | Batch size per device | 1 | Controls memory usage per GPU |
| `n_device` | Number of devices | 8 | Used for distributed training calculations |
| `optim` | Optimizer type | adamw_torch_fused | Affects training dynamics and convergence |
| `steps` | Number of training steps | 500 | Total training duration |
| `learning_rate` | Learning rate | 0.00001 | Controls how quickly weights are updated |
| `weight_decay` | Weight decay for optimizer | 0.1 | Regularization to prevent overfitting |
| `warmup_steps` | Warmup steps for learning rate scheduler | 0 | Affects learning rate schedule |
| `gradient_accumulation_steps` | Steps to accumulate before update | 16 | Enables larger effective batch sizes |
| `max_grad_norm` | Max gradient norm for clipping | 1.0 | Prevents gradient explosion |
| `ep_size` | Expert parallelism size | 2 | Number of GPUs per expert group |

Sources: [configs/base.yaml:1-31]()

## Expert Parallelism Specific Configuration

The `ep_size` parameter is specific to expert parallelism training. It determines how many GPUs are allocated to each expert group during distributed training.

```mermaid
flowchart TD
    A["Expert Parallelism Configuration"] --> B["ep_size = 2"]
    B --> C["Distribution of Experts Across GPUs"]
    
    subgraph "8 GPUs (n_device=8)"
        D1["Expert Group 1 (GPUs 0-1)"]
        D2["Expert Group 2 (GPUs 2-3)"]
        D3["Expert Group 3 (GPUs 4-5)"]
        D4["Expert Group 4 (GPUs 6-7)"]
    end
    
    C --> D1
    C --> D2
    C --> D3
    C --> D4
    
    E["torchrun --nproc-per-node=8"] --> C
```

**Diagram: Expert Parallelism Configuration**

When `ep_size` is set to 2 and the script is run with 8 GPUs (as specified by `--nproc-per-node=8` in `train_ep.sh`), the system will create 4 expert groups, each spanning 2 GPUs.

Sources: [configs/base.yaml:31](), [scripts/train_ep.sh:6]()

## Effective Batch Size Calculation

The effective batch size in the ESFT system is calculated as:

```
Effective Batch Size = per_device_batch_size × n_device × gradient_accumulation_steps
```

With the default configuration:
- `per_device_batch_size` = 1
- `n_device` = 8
- `gradient_accumulation_steps` = 16

The effective batch size is 1 × 8 × 16 = 128.

Sources: [configs/base.yaml:6-7](), [configs/base.yaml:29]()

## Creating Custom Training Configurations

To create a custom training configuration:

1. Copy the base configuration file: `configs/base.yaml`
2. Modify the parameters according to your requirements
3. Pass the custom configuration file to the training script using the `--train_config` parameter

```mermaid
flowchart LR
    A["configs/base.yaml"] --> B["configs/custom.yaml"]
    B --> C["train.py / train_ep.py"]
    
    subgraph "Common Customizations"
        D1["Adjust learning_rate"]
        D2["Modify steps"]
        D3["Change batch_size"] 
        D4["Tune eval_steps/save_steps"]
    end
    
    B --> D1
    B --> D2
    B --> D3
    B --> D4
```

**Diagram: Creating Custom Training Configurations**

Sources: [configs/base.yaml:1-31](), [scripts/train.sh:7-12](), [scripts/train_ep.sh:6-11]()

## Recommended Configuration for Different Scenarios

### Memory-Limited Environment

```yaml
per_device_batch_size: 1
gradient_accumulation_steps: 32
gradient_checkpointing: true
seq_length: 2048
```

### High-Performance Environment

```yaml
per_device_batch_size: 2
gradient_accumulation_steps: 8
seq_length: 4096
steps: 1000
```

### Quick Iteration / Testing

```yaml
steps: 100
eval_steps: 50
save_steps: 50
logging_steps: 5
```

Sources: [configs/base.yaml:1-31]()

---

# Page: Model Architecture

# Model Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [deepseek/configuration_deepseek.py](deepseek/configuration_deepseek.py)
- [deepseek/modeling_deepseek.py](deepseek/modeling_deepseek.py)

</details>



This document provides a detailed overview of the DeepseekV2 model architecture used in the ESFT (Expert Selection for Fine-Tuning) system. It explains the foundational model architecture, the Mixture of Experts (MoE) implementation, and how the model is adapted for the ESFT technique. For information about the overall ESFT system and workflow, see [Overview](#1).

## DeepseekV2 Model Architecture Overview

The DeepseekV2 model is a transformer-based language model that employs a Mixture of Experts (MoE) architecture to enhance model capacity while maintaining reasonable computational requirements. The model follows a decoder-only architecture similar to other large language models but incorporates MoE layers for more efficient scaling.

```mermaid
flowchart TD
    subgraph "DeepseekV2Model"
        A["Input Embeddings"] --> B["Decoder Layers (x N)"]
        B --> C["Final Layer Norm"]
        C --> D["Output (hidden states)"]
        
        subgraph "DeepseekV2DecoderLayer"
            E["Input LayerNorm"] --> F["Self-Attention"]
            F --> G["Residual Connection"]
            G --> H["Post-Attention LayerNorm"]
            H --> I["MLP or MoE Layer"]
            I --> J["Residual Connection"]
        end
    end
    
    subgraph "DeepseekV2ForCausalLM"
        D --> K["Language Model Head"]
        K --> L["Output Logits"]
    end
```

The architecture consists of the following key components:

1. **Input Embeddings**: Converts token IDs into continuous vector representations
2. **Decoder Layers**: A stack of `N` transformer decoder layers (typically 30-32)
3. **Layer Normalization**: Normalizes outputs for stability
4. **Language Model Head**: Projects hidden states to vocabulary logits

Sources: [deepseek/modeling_deepseek.py:1398-1582](), [deepseek/modeling_deepseek.py:1194-1280](), [deepseek/modeling_deepseek.py:1584-1787]()

## DeepseekV2 Configuration

The DeepseekV2 model is highly configurable, with parameters controlling everything from model dimensions to expert configuration. Key configuration parameters include:

| Parameter | Default | Description |
|-----------|---------|-------------|
| `vocab_size` | 102400 | Vocabulary size |
| `hidden_size` | 4096 | Dimension of hidden representations |
| `intermediate_size` | 11008 | Dimension of MLP representations |
| `moe_intermediate_size` | 1407 | Dimension of MoE representations |
| `num_hidden_layers` | 30 | Number of decoder layers |
| `num_attention_heads` | 32 | Number of attention heads |
| `n_shared_experts` | None | Number of shared experts |
| `n_routed_experts` | None | Number of routed experts |
| `num_experts_per_tok` | None | Number of experts selected per token |
| `moe_layer_freq` | 1 | Frequency of MoE layers |
| `first_k_dense_replace` | 0 | Number of dense layers at the beginning |

The configuration defines whether a layer uses standard MLP or Mixture of Experts, based on parameters like `n_routed_experts` and `moe_layer_freq`.

Sources: [deepseek/configuration_deepseek.py:7-206]()

## Attention Mechanism

The DeepseekV2 model uses a sophisticated attention mechanism that differs from standard multi-head attention:

```mermaid
flowchart LR
    subgraph "DeepseekV2Attention"
        A["Hidden States"] --> B["Query Projection"]
        A --> C["Key-Value Projection"]
        
        B --> D["Q ROPE Heads"]
        B --> E["Q Non-ROPE Heads"]
        
        C --> F["K ROPE Heads"]
        C --> G["K Non-ROPE Heads"]
        C --> H["Value Heads"]
        
        D --> I["Apply RoPE"]
        F --> I
        
        E --> J["Attention Computation"]
        G --> J
        I --> J
        H --> J
        
        J --> K["Output Projection"]
        K --> L["Output"]
    end
```

Key features of the attention mechanism:

1. **Split Head Dimensions**: Query and key heads are split into RoPE and non-RoPE components
2. **Rotary Position Embeddings (RoPE)**: Applied to a portion of the attention heads
3. **Low-Rank Adaptation**: Uses LoRA-style projections for query and key-value
4. **Variable Head Dimensions**: Different dimensions for query, key, and value heads

The attention mechanism provides significant flexibility and efficiency in processing sequence data.

Sources: [deepseek/modeling_deepseek.py:679-908](), [deepseek/modeling_deepseek.py:912-1191]()

## Mixture of Experts (MoE) Architecture

The MoE architecture is a core feature of DeepseekV2, allowing the model to scale capacity without proportional computation increases:

```mermaid
flowchart TD
    subgraph "DeepseekV2MoE"
        A["Input Hidden States"] --> B["MoEGate"]
        B --> C["Expert Selection"]
        
        C --> D1["Expert 1"]
        C --> D2["Expert 2"]
        C --> D3["Expert 3"]
        C --> D4["Expert N"]
        
        D1 --> E["Weight Combination"]
        D2 --> E
        D3 --> E
        D4 --> E
        
        E --> F["Output Hidden States"]
        
        G["Shared Experts (Optional)"] --> F
        A --> G
    end
    
    subgraph "MoEGate"
        H["Computing Expert Scores"] --> I["Top-k Selection"]
        I --> J["Weight Normalization"]
        J --> K["Auxiliary Loss Computation"]
    end
```

### MoE Components

1. **Experts**: Individual feed-forward networks (`DeepseekV2MLP`) specialized for different functions
2. **Gating Mechanism**: Determines which experts to use for each token
3. **Shared Experts (Optional)**: Processes all tokens, regardless of gating
4. **Expert Parallelism**: Distributes experts across GPUs for training efficiency

### Expert Selection Process

For each token in the input sequence:
1. Compute a score for each expert using the gating network
2. Select top-k experts based on scores
3. Forward the token through selected experts
4. Combine expert outputs using normalized weights

### Auxiliary Loss

The MoE also includes an auxiliary loss to balance expert usage, preventing cases where only a few experts are actively used.

Sources: [deepseek/modeling_deepseek.py:549-660](), [deepseek/modeling_deepseek.py:421-525]()

## Expert Parallelism

DeepseekV2 supports expert parallelism, a technique to distribute experts across multiple GPUs:

```mermaid
flowchart LR
    subgraph "Expert Parallelism"
        A["Input Tokens"] --> B["Expert Groups"]
        
        subgraph "Expert Groups"
            C1["GPU 0: Experts 1-8"]
            C2["GPU 1: Experts 9-16"]
            C3["GPU 2: Experts 17-24"]
            C4["GPU 3: Experts 25-32"]
        end
        
        B --> D["All-to-All Communication"]
        D --> E["Process Tokens by Experts"]
        E --> F["All-to-All Communication"]
        F --> G["Output Tokens"]
    end
```

Expert parallelism works by:
1. Distributing experts across GPUs, with each GPU responsible for a subset of experts
2. Using `All2All` communication to route tokens to the correct GPU based on expert assignment
3. Processing tokens on their assigned GPUs
4. Using another `All2All` operation to return processed tokens to their original sequence

This approach allows training models with a large number of experts without requiring all experts to fit on a single GPU.

Sources: [deepseek/modeling_deepseek.py:93-112](), [deepseek/modeling_deepseek.py:618-660]()

## ESFT Adaptation for MoE Models

The ESFT (Expert Selection for Fine-Tuning) technique adapts the DeepseekV2 model by selectively enabling certain experts for training while keeping others frozen. This approach allows for more efficient fine-tuning on specific tasks.

```mermaid
flowchart TD
    subgraph "ESFT Process"
        A["Base MoE Model"] --> B["Evaluate Expert Performance"]
        B --> C["Generate Expert Scores"]
        C --> D["Create Expert Configuration"]
        D --> E["Apply ESFT Adaptation"]
        
        subgraph "Expert Configuration"
            F1["Expert 1: Trainable"]
            F2["Expert 2: Frozen"]
            F3["Expert 3: Trainable"]
            F4["Expert 4: Frozen"]
            F5["Expert N: Trainable"]
        end
        
        E --> G["Fine-tune Model"]
    end
```

The ESFT adaptation:
1. Evaluates experts to determine their importance for specific tasks
2. Selects experts to train based on evaluation scores
3. Freezes non-selected experts to preserve their general capabilities
4. Ensures knowledge transfer from frozen to trainable experts during fine-tuning

This selective training approach enables more parameter-efficient fine-tuning while maintaining the overall model capabilities.

During training, data types may be converted between trainable experts (fp32) and frozen experts (bf16) to ensure proper aggregation in the MoE layer.

Sources: [deepseek/modeling_deepseek.py:410-417]()

## DeepseekV2 Model Components Interaction

The following diagram illustrates how the different components of the DeepseekV2 model interact during forward processing:

```mermaid
sequenceDiagram
    participant Input as "Input IDs"
    participant Model as "DeepseekV2Model"
    participant Embed as "Embedding Layer"
    participant Decoder as "Decoder Layers"
    participant Attention as "DeepseekV2Attention"
    participant MoE as "DeepseekV2MoE"
    participant LM as "LM Head"
    participant Output as "Output Logits"
    
    Input->>Model: input_ids
    Model->>Embed: Embed tokens
    
    loop For each decoder layer
        Embed->>Decoder: hidden_states
        Decoder->>Attention: Process attention
        Attention->>Decoder: attention_output
        
        alt is MoE layer
            Decoder->>MoE: Process with experts
        else is MLP layer
            Decoder->>Decoder: Process with MLP
        end
        
        Decoder->>Decoder: Add residual connections
    end
    
    Decoder->>Model: final_hidden_states
    Model->>LM: Project to vocabulary
    LM->>Output: logits
```

This sequence shows how information flows through the model, with MoE layers selectively replacing standard MLP layers based on configuration parameters.

Sources: [deepseek/modeling_deepseek.py:1434-1582](), [deepseek/modeling_deepseek.py:1618-1681]()

## Summary

The DeepseekV2 model architecture represents a sophisticated approach to large language modeling, leveraging Mixture of Experts to increase model capacity without proportional increases in computational requirements. Key architectural components include:

1. A transformer decoder architecture with specialized attention mechanisms
2. MoE layers that selectively route tokens to specialized expert networks
3. Support for expert parallelism to distribute training across GPUs
4. ESFT adaptation that enables selective expert fine-tuning

This architecture provides the foundation for the ESFT technique, which selects and fine-tunes specific experts for particular tasks, enabling more efficient adaptation while maintaining general capabilities.

---

# Page: DeepseekV2 Model

# DeepseekV2 Model

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [deepseek/configuration_deepseek.py](deepseek/configuration_deepseek.py)
- [deepseek/modeling_deepseek.py](deepseek/modeling_deepseek.py)

</details>



## Overview

This document provides a technical description of the DeepseekV2 model architecture implemented in the DeepSeek ESFT (Expert Selection for Fine-Tuning) codebase. It covers the model's structure, components, and implementation details. For information about adapting the model using ESFT techniques, see [ESFT Adaptation](#4.2).

## Model Architecture

The DeepseekV2 model is a transformer-based language model that employs a decoder-only architecture with Mixture of Experts (MoE) capabilities. It is implemented as two main classes: `DeepseekV2Model` (the base model) and `DeepseekV2ForCausalLM` (the model with a language modeling head).

```mermaid
graph TD
    subgraph "DeepseekV2Model Architecture"
        A["DeepseekV2Model"] --> B["Embedding Layer"]
        A --> C["DeepseekV2DecoderLayer x N"]
        A --> D["Normalization Layer"]
        
        C --> E["Self-Attention"]
        C --> F["Feedforward Network"]
        
        E --> G["DeepseekV2Attention/\nDeepseekV2FlashAttention2"]
        F --> H["DeepseekV2MLP/\nDeepseekV2MoE"]
        
        subgraph "For Causal LM"
            I["DeepseekV2ForCausalLM"] --> A
            I --> J["LM Head"]
        end
    end
```

Sources: [deepseek/modeling_deepseek.py:1398-1582](). [deepseek/modeling_deepseek.py:1584-1786]().

### Core Components

The model consists of the following core components:

1. **Input Embeddings**: Converts token IDs into dense vector representations
2. **Decoder Layers**: Series of transformer decoder layers (typically 30-32)
3. **Normalization**: RMS normalization applied to the output of the last layer
4. **Language Modeling Head**: Linear projection to vocabulary size (in `DeepseekV2ForCausalLM`)

```mermaid
flowchart TD
    subgraph "DeepseekV2 Processing Flow"
        A["Input Tokens\n(input_ids)"] --> B["Embedding Layer\n(embed_tokens)"]
        B --> C["Decoder Layers\n(layers)"]
        C --> D["RMS Norm\n(norm)"]
        D --> E["LM Head\n(lm_head)"]
        E --> F["Output Logits"]
    end
```

Sources: [deepseek/modeling_deepseek.py:1398-1426](). [deepseek/modeling_deepseek.py:1584-1595]().

## Model Configuration

The DeepseekV2 model is configured through the `DeepseekV2Config` class, which defines all the parameters needed to instantiate the model.

### Key Configuration Parameters

| Parameter | Default | Description |
|-----------|---------|-------------|
| `vocab_size` | 102400 | Vocabulary size of the model |
| `hidden_size` | 4096 | Dimension of hidden representations |
| `intermediate_size` | 11008 | Dimension of MLP representations |
| `moe_intermediate_size` | 1407 | Dimension of MoE representations |
| `num_hidden_layers` | 30 | Number of hidden layers in the decoder |
| `num_attention_heads` | 32 | Number of attention heads |
| `n_shared_experts` | None | Number of shared experts |
| `n_routed_experts` | None | Number of routed experts |
| `num_experts_per_tok` | None | Number of experts selected per token |
| `moe_layer_freq` | 1 | Frequency of MoE layers |
| `first_k_dense_replace` | 0 | Number of dense layers in shallow layers |

Sources: [deepseek/configuration_deepseek.py:7-206]().

## Decoder Layer

The `DeepseekV2DecoderLayer` is the fundamental building block of the model. Each decoder layer consists of:

1. A self-attention mechanism
2. A feed-forward network (either standard MLP or Mixture of Experts)
3. Layer normalization and residual connections

```mermaid
flowchart LR
    subgraph "DeepseekV2DecoderLayer"
        input["Input"] --> ln1["Input LayerNorm"]
        ln1 --> attn["Self-Attention"]
        attn --> add1["+ Input (Residual)"]
        add1 --> ln2["Post-Attention LayerNorm"]
        ln2 --> ffn["Feed-Forward Network\n(MLP or MoE)"]
        ffn --> add2["+ Add1 (Residual)"]
        add2 --> output["Output"]
    end
```

Sources: [deepseek/modeling_deepseek.py:1194-1279]().

The feed-forward network in each layer can be either:
- A standard MLP (`DeepseekV2MLP`) for dense layers
- A Mixture of Experts layer (`DeepseekV2MoE`) based on the configuration

The decision between MLP and MoE is determined by:
```python
self.mlp = (
    DeepseekV2MoE(config)
    if (
        config.n_routed_experts is not None
        and layer_idx >= config.first_k_dense_replace
        and layer_idx % config.moe_layer_freq == 0
    )
    else DeepseekV2MLP(config)
)
```

Sources: [deepseek/modeling_deepseek.py:1203-1211]().

## Attention Mechanism

The DeepseekV2 model implements two attention mechanisms:

1. `DeepseekV2Attention`: Standard attention implementation
2. `DeepseekV2FlashAttention2`: Optimized implementation using the Flash Attention algorithm

```mermaid
flowchart TD
    subgraph "DeepseekV2Attention"
        A["Hidden States"] --> B["Query Projection"]
        A --> C["Key/Value Projection"]
        
        B --> D["Q Split:\nRoPE + NoPE"]
        C --> E["K Split:\nRoPE + NoPE"]
        C --> F["Value States"]
        
        D --> G["Apply Rotary\nPositional Encoding"]
        E --> G
        
        G --> H["Recombine\nQuery/Key States"]
        
        H --> I["Compute Attention\nWeights"]
        I --> J["Apply Attention\nto Values"]
        J --> K["Output Projection"]
        
        K --> L["Output"]
    end
```

Sources: [deepseek/modeling_deepseek.py:679-908](). [deepseek/modeling_deepseek.py:912-1185]().

### Key Attention Features

- **Dual Head Dimensions**: Uses different dimensions for attention heads (`qk_rope_head_dim`, `qk_nope_head_dim`, and `v_head_dim`)
- **Hybrid Position Encoding**: Combines RoPE (Rotary Position Embedding) with non-positional embeddings
- **Attention Scaling**: Special scaling techniques for longer context lengths

### Rotary Position Embeddings

The model implements several variants of rotary positional embeddings:

1. `DeepseekV2RotaryEmbedding`: Basic rotary embeddings
2. `DeepseekV2LinearScalingRotaryEmbedding`: Linear scaling for longer contexts
3. `DeepseekV2DynamicNTKScalingRotaryEmbedding`: Dynamic NTK scaling for extrapolation
4. `DeepseekV2YarnRotaryEmbedding`: YaRN (Yet another RoPE extension) method

Sources: [deepseek/modeling_deepseek.py:135-348]().

## Mixture of Experts Architecture

The Mixture of Experts (MoE) architecture is a key feature of the DeepseekV2 model, allowing it to scale model capacity without proportionally increasing computation.

```mermaid
flowchart TD
    subgraph "DeepseekV2MoE"
        A["Input"] --> B["MoEGate"]
        B --> C["Expert Selection"]
        
        C --> D["Expert 1"]
        C --> E["Expert 2"]
        C --> F["Expert 3"]
        C --> G["Expert N"]
        
        D --> H["Weight Combination"]
        E --> H
        F --> H
        G --> H
        
        H --> I["Output"]
        
        J["Shared Experts\n(Optional)"] --> K["+ Output (Optional)"]
        I --> K
        
        K --> L["Final Output"]
    end
```

Sources: [deepseek/modeling_deepseek.py:549-617]().

### Expert Gating

The `MoEGate` class determines which experts to use for each token:

1. Computes a routing score for each expert
2. Selects the top-k experts for each token
3. Normalizes the weights assigned to selected experts
4. Computes an auxiliary load balancing loss during training

```mermaid
flowchart TD
    subgraph "MoEGate Decision Flow"
        A["Token Representation"] --> B["Compute Expert Scores"]
        B --> C["Select Top-k Experts"]
        C --> D["Normalize Expert Weights"]
        D --> F["Return Selected Experts\nand Weights"]
        
        subgraph "Training Only"
            B --> E["Compute Auxiliary Load\nBalancing Loss"]
            E --> F
        end
    end
```

Sources: [deepseek/modeling_deepseek.py:421-525]().

### Expert Types and Distribution

The DeepseekV2 model supports two types of experts:

1. **Routed Experts**: Selected dynamically through the gating mechanism
2. **Shared Experts**: Applied to all tokens (similar to a standard MLP)

When using expert parallelism, experts can be distributed across multiple GPUs:

```mermaid
flowchart LR
    subgraph "Expert Parallelism"
        A["Input Tokens"] --> B["MoEGate"]
        B --> C["Distribute Tokens\nto Expert Groups"]
        
        subgraph "GPU 0"
            D["Experts 0-N/G"]
        end
        
        subgraph "GPU 1"
            E["Experts N/G-(2N)/G"]
        end
        
        subgraph "GPU G-1"
            F["Experts (G-1)N/G-N"]
        end
        
        C --> D
        C --> E
        C --> F
        
        D --> G["All-to-All\nCommunication"]
        E --> G
        F --> G
        
        G --> H["Combine Expert\nOutputs"]
        H --> I["Final Output"]
    end
```

Sources: [deepseek/modeling_deepseek.py:553-660]().

## Model Instantiation and Usage

The DeepseekV2 model is typically instantiated and used as follows:

1. Create a configuration object (`DeepseekV2Config`)
2. Instantiate the model (`DeepseekV2Model` or `DeepseekV2ForCausalLM`)
3. Load pre-trained weights (optional)
4. Process inputs through the model

Example usage pattern:
```python
from transformers import DeepseekV2ForCausalLM, DeepseekV2Config

# Create configuration
config = DeepseekV2Config()

# Initialize model
model = DeepseekV2ForCausalLM(config)

# Forward pass (simplified)
outputs = model(input_ids, attention_mask=attention_mask)
logits = outputs.logits
```

Sources: [deepseek/modeling_deepseek.py:1618-1681]().

## Integration with ESFT

The DeepseekV2 model is designed to integrate with the ESFT (Expert Selection for Fine-Tuning) system. The model's MoE architecture allows selective training of specific experts while keeping others frozen, which is the core mechanism of ESFT. For details on how the model is adapted for ESFT, see [ESFT Adaptation](#4.2).

---

# Page: ESFT Adaptation

# ESFT Adaptation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [esft.py](esft.py)

</details>



## Purpose and Scope

This document describes the Expert-Specialized Fine-Tuning (ESFT) Adaptation mechanism - a core component of the ESFT system that enables selective fine-tuning of large language models with Mixture-of-Experts (MoE) architecture. ESFT Adaptation is responsible for transforming a pre-trained MoE model into a partially trainable model where only task-relevant experts are fine-tuned while other parameters remain frozen.

For information about the overall DeepseekV2 model architecture, see [DeepseekV2 Model](#4.1). For details on the Mixture of Experts architecture, see [Mixture of Experts Architecture](#4.3).

## Core Concept

ESFT Adaptation is based on the insight that different downstream tasks require different types of expertise. Rather than fine-tuning an entire MoE model for a specific task (which is computationally expensive and can lead to catastrophic forgetting), ESFT selectively updates only the experts that are most relevant to the target task.

```mermaid
flowchart TD
    A["Base MoE Model"] --> B["ESFT Adaptation"]
    B --> C["Task-Specialized Model"]
    
    subgraph "ESFT Adaptation Process"
        D["Load Expert Configuration"] --> E["Freeze All Parameters"]
        E --> F["Selectively Unfreeze<br>Task-Relevant Experts"]
    end
    
    B --- D
    
    subgraph "Results"
        G["Reduced Training Time"]
        H["Lower Resource Requirements"]
        I["Maintained General Capabilities"]
        J["Enhanced Task Performance"]
    end
    
    C --> G
    C --> H
    C --> I
    C --> J
```

Sources: [README.md:10-10](), [esft.py:59-77]()

## Implementation Details

The ESFT adaptation mechanism is primarily implemented in the `to_esft` function in `esft.py`. This function takes a model and an adapter configuration as input and selectively enables or disables training for specific experts based on the configuration.

### Parameter Transformation Mechanism

ESFT uses a parameter transformation approach to control which parts of the model can be updated during training:

```mermaid
flowchart LR
    A["Model Parameters"] --> B{"Parameter Type?"}
    B -->|"Task-Relevant Expert"| C["Keep as Parameter<br>(Trainable)"]
    B -->|"Other Parameters"| D["Convert to Buffer<br>(Frozen)"]
    
    subgraph "Implementation Functions"
        E["to_param()"]
        F["to_buffer()"]
    end
    
    C -.-> E
    D -.-> F
```

Sources: [esft.py:8-41](), [esft.py:59-77]()

### Parameter Conversion Functions

The core of ESFT Adaptation relies on two key functions:

1. `to_buffer()`: Converts module parameters to buffers, making them non-trainable during backpropagation
2. `to_param()`: Converts buffers back to parameters, making them trainable

This parameter-buffer conversion mechanism allows for fine-grained control over which components of the model participate in gradient updates during training.

#### Parameter to Buffer Conversion

```mermaid
flowchart TD
    A["to_buffer(module)"] --> B["Iterate through module parameters"]
    B --> C["Convert each parameter to buffer"]
    C --> D["Mark original parameter names in module.param_list"]
    
    subgraph "Result"
        E["Parameters become buffers:<br>- Not tracked in optimizer<br>- No gradient updates<br>- Preserved values"]
    end
```

Sources: [esft.py:8-26]()

#### Buffer to Parameter Conversion

```mermaid
flowchart TD
    A["to_param(module)"] --> B["Read module.param_list"]
    B --> C["Convert listed buffers back to parameters"]
    
    subgraph "Result"
        D["Buffers become parameters:<br>- Tracked in optimizer<br>- Receive gradient updates<br>- Can be modified during training"]
    end
```

Sources: [esft.py:28-41]()

### ESFT Adaptation Process

The main adaptation function `to_esft()` implements the following workflow:

```mermaid
flowchart TD
    A["to_esft(model, adapter_config)"] --> B{{"Handle non-expert modules"}}
    B -->|"If non_expert_modules=False"| C["Freeze entire model<br>(to_buffer)"]
    B -->|"If non_expert_modules=True"| D["Unfreeze entire model<br>(to_param)"]
    
    C --> E["Process each model layer"]
    D --> E
    
    E --> F{{"Is MoE layer?"}}
    F -->|"No"| E
    F -->|"Yes"| G{{"Handle shared experts"}}
    
    G -->|"If shared_experts=True"| H["Unfreeze shared experts<br>(to_param)"]
    G -->|"If shared_experts=False"| I["Freeze shared experts<br>(to_buffer)"]
    
    H --> J["Process each expert in layer"]
    I --> J
    
    J --> K{{"Is expert in trainable_experts list?"}}
    K -->|"Yes"| L["Unfreeze expert<br>(to_param)"]
    K -->|"No"| M["Freeze expert<br>(to_buffer)"]
    
    L --> J
    M --> J
```

Sources: [esft.py:59-77]()

## Expert Selection Details

The ESFT adaptation takes an expert configuration JSON that specifies which experts should be trainable for a given task. This configuration is typically generated by the Expert Evaluation System based on expert scoring (see [Expert Scoring](#2.1) and [Expert Configuration Generation](#2.2)).

### Expert Configuration Format

The expert configuration is a JSON object that specifies which experts should be trainable for each layer. Here's an example structure:

```
{
  "non_expert_modules": false,
  "shared_experts": false,
  "experts": {
    "0": [1, 3, 5],
    "1": [0, 2, 7],
    "2": [4, 6],
    ...
  }
}
```

In this example, for layer 0, experts 1, 3, and 5 will be trainable, while all other experts will be frozen.

Sources: [esft.py:59-77]()

## Loading and Using ESFT Models

The ESFT system provides utility functions for loading models with ESFT adaptation:

### Loading a Base Model with ESFT Adaptation

```mermaid
flowchart LR
    A["load_esft_model()"] --> B["Load base model"]
    B --> C["Load adapter config"]
    C --> D["Apply ESFT adaptation<br>(to_esft)"]
    D --> E["Load adapter weights"]
    E --> F["Adapted Model"]
    
    subgraph "Alternative Flow"
        G["load_base_model()"]
        H["add_adapter()"]
        
        G --> H
        H --> F
    end
```

The system provides two approaches for loading ESFT-adapted models:

1. **Integrated approach**: Using `load_esft_model()` to load a base model and apply ESFT adaptation in one step
2. **Sequential approach**: Using `load_base_model()` followed by `add_adapter()` for more control over the process

Sources: [esft.py:101-135]()

## Integration with Training Pipeline

ESFT Adaptation is a key component in the training pipeline. After expert scoring and configuration generation, the model is adapted using ESFT before training begins.

```mermaid
flowchart TD
    A["Base MoE Model"] --> B["Expert Evaluation"]
    B --> C["Expert Scoring"]
    C --> D["Expert Configuration Generation"]
    D --> E["ESFT Adaptation"]
    E --> F["Fine-tuning with Selected Experts"]
    F --> G["Task-Specialized Model"]
    
    subgraph "ESFT Adaptation Implementation"
        H["1. Load model"]
        I["2. Load expert configuration"]
        J["3. Apply to_esft()"]
        K["4. Begin training"]
        
        H --> I
        I --> J
        J --> K
    end
    
    E -.-> H
```

During training, the optimizer only updates the parameters of the unfrozen experts, making training more efficient and focused on task-relevant knowledge.

Sources: [README.md:79-97](), [esft.py:59-77]()

## Technical Implementation Details

The ESFT adaptation mechanism makes extensive use of PyTorch's parameter management system. Here's a detailed look at the technical aspects:

### Parameter vs. Buffer in PyTorch

In PyTorch, there are two types of tensors that can be associated with a module:
- **Parameters**: Registered with `register_parameter()` or by assigning to `nn.Parameter`. These are tracked by optimizers and updated during backpropagation.
- **Buffers**: Registered with `register_buffer()`. These are not tracked by optimizers and remain constant during training unless explicitly modified.

ESFT leverages this distinction to control which parts of the model participate in training.

### Recursive Parameter Management

ESFT uses recursive functions to traverse the module hierarchy:

1. `recursive_getattr()`: Retrieves nested module attributes using dot notation
2. `recursive_setattr()`: Sets nested module attributes using dot notation

These utility functions enable precise targeting of specific components within the model's complex hierarchy.

Sources: [esft.py:43-57]()

## Practical Usage

To use ESFT adaptation in practice:

1. Generate an expert configuration using the expert scoring system:
   ```
   python scripts/expert/generate_expert_config.py --eval_datasets=task_name --expert_scores_dir=results/expert_scores --output_dir=results/expert_configs
   ```

2. Apply ESFT adaptation during training:
   ```
   python train.py --base_model_path=model_path --expert_config=results/expert_configs/task_name.json --train_dataset=task_name
   ```

The training process will then only update the task-relevant experts, providing efficient and effective fine-tuning.

Sources: [README.md:67-97]()

---

# Page: Mixture of Experts Architecture

# Mixture of Experts Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [deepseek/modeling_deepseek.py](deepseek/modeling_deepseek.py)
- [train_ep.py](train_ep.py)

</details>



## Purpose and Scope

This document details the Mixture of Experts (MoE) architecture implemented in the DeepSeek ESFT system. It explains the core components of the MoE implementation, how experts are selected and utilized during inference and training, and how expert parallelism is achieved for distributed training. For information about how ESFT adapts the MoE architecture for efficient fine-tuning, see [ESFT Adaptation](#4.2).

## Overview of Mixture of Experts

The Mixture of Experts architecture is a neural network design pattern that replaces dense layers with a collection of specialized "expert" networks, each focusing on different aspects of the input data. A gating network routes inputs to the most appropriate experts, allowing the model to efficiently scale its capacity without a proportional increase in computational cost.

```mermaid
flowchart TD
    A["Input Tokens"] --> B["Gating Network"]
    B --> C["Expert Selection"]
    C --> D1["Expert 1"]
    C --> D2["Expert 2"]
    C --> D3["Expert 3"]
    C --> D4["Expert N"]
    D1 --> E["Weighted Combination"]
    D2 --> E
    D3 --> E
    D4 --> E
    E --> F["Output"]
    
    B -.-> G["Auxiliary Loss<br>for Load Balancing"]
    G -.-> E
```

In DeepSeek's implementation, each expert is a feed-forward neural network (FFN) layer, and the gating network decides which experts process each token in the input sequence.

Sources: [deepseek/modeling_deepseek.py:549-661]()

## Core Components

### DeepseekV2MoE Class

The `DeepseekV2MoE` class is the main implementation of the MoE layer in the DeepSeek model. It replaces traditional MLP layers in selected transformer blocks.

```mermaid
classDiagram
    class DeepseekV2MoE {
        +experts: ModuleList
        +gate: MoEGate
        +shared_experts: DeepseekV2MLP
        +ep_size: int
        +experts_per_rank: int
        +ep_rank: int
        +forward(hidden_states)
        +moe_ep(x, topk_ids)
    }
    class MoEGate {
        +weight: Parameter
        +top_k: int
        +n_routed_experts: int
        +forward(hidden_states)
    }
    class DeepseekV2MLP {
        +gate_proj: Linear
        +up_proj: Linear
        +down_proj: Linear
        +act_fn: Function
        +forward(x)
    }
    
    DeepseekV2MoE --> MoEGate: contains
    DeepseekV2MoE --> "n" DeepseekV2MLP: contains experts
    DeepseekV2MoE --> DeepseekV2MLP: contains shared_experts
```

Key initialization parameters:
- `n_routed_experts`: Number of specialist experts
- `num_experts_per_tok`: Number of experts to route each token to
- `ep_size`: Number of devices for expert parallelism
- `n_shared_experts`: Number of shared experts (optional)

Sources: [deepseek/modeling_deepseek.py:549-617]()

### MoEGate Class

The `MoEGate` class implements the routing mechanism that determines which experts should process each token.

```mermaid
flowchart TD
    A["Hidden States<br>(Batch, Seq_Len, Hidden_Size)"] --> B["Compute Gating Scores<br>Linear + Softmax"]
    B --> C["Expert Selection<br>Top-K"]
    
    subgraph "Selection Methods"
        D1["Greedy Selection"]
        D2["Group-Limited Greedy Selection"]
    end
    
    C --> D1
    C --> D2
    
    D1 --> E["Normalize Weights<br>(Optional)"]
    D2 --> E
    
    E --> F["Auxiliary Loss<br>Computation<br>(During Training)"]
    
    F --> G["Return:<br>topk_idx, topk_weight, aux_loss"]
```

The gating mechanism uses several key techniques:
- **Scoring Function**: Uses softmax to compute expert assignment probabilities
- **Top-K Selection**: Selects the top K experts for each token using one of several methods:
  - Greedy: Simply choose K experts with highest scores
  - Group-limited greedy: Limited number of experts per group to ensure balanced distribution
- **Load Balancing**: Computes an auxiliary loss to encourage uniform expert utilization

Sources: [deepseek/modeling_deepseek.py:421-525]()

### Expert Implementation (DeepseekV2MLP)

Each expert is implemented as a `DeepseekV2MLP` instance, which is a feed-forward neural network.

```mermaid
flowchart LR
    A["Input<br>(hidden_states)"] --> B["gate_proj<br>Linear Layer"]
    A --> C["up_proj<br>Linear Layer"]
    B --> D["Activation<br>Function"]
    D --> E["Element-wise<br>Multiplication"]
    C --> E
    E --> F["down_proj<br>Linear Layer"] --> G["Output"]
```

The MLP uses a SwiGLU-like activation function, with the key computation being:
```
down_proj(act_fn(gate_proj(x)) * up_proj(x))
```

Sources: [deepseek/modeling_deepseek.py:395-418]()

## Expert Selection and Routing

### Selection Process

1. The `MoEGate` computes a score for each expert for each token
2. Top-K experts are selected for each token using one of several methods
3. Weights are normalized to sum to 1 (if configured)
4. During training, an auxiliary loss is computed to encourage balanced expert utilization

### Token Routing

```mermaid
flowchart TD
    A["Input Tokens<br>(Batch, Seq_Len, Hidden)"] --> B["MoEGate"]
    B --> C["topk_idx, topk_weight, aux_loss"]
    
    A --> D["Repeat Input for<br>Each Selected Expert"]
    C --> E["Route Tokens<br>to Experts"]
    D --> E
    
    E --> F1["Expert 1"]
    E --> F2["Expert 2"]
    E --> F3["Expert N"]
    
    F1 --> G["Weighted<br>Combination"]
    F2 --> G
    F3 --> G
    
    C --> G
    
    G --> H["Add Auxiliary<br>Loss (Training)"]
    
    I["Shared Expert<br>(Optional)"] --> J["Additional<br>Processing"]
    A --> I
    H --> J
    
    J --> K["Final Output"]
```

The key routing logic is implemented in the `forward` method of `DeepseekV2MoE`:

1. Get expert assignments from the gate network
2. Reshape inputs to be routed to experts
3. Compute expert outputs for each token
4. Combine outputs using the weighted sum based on gate scores
5. Add auxiliary loss during training
6. Add shared expert output if configured

Sources: [deepseek/modeling_deepseek.py:598-617]()

## Expert Parallelism

Expert parallelism is a technique to distribute experts across multiple GPUs to enable efficient training of large MoE models.

```mermaid
flowchart TD
    subgraph "Device 0"
        A1["Experts 0-3"]
    end
    
    subgraph "Device 1"
        A2["Experts 4-7"]
    end
    
    subgraph "Device 2"
        A3["Experts 8-11"]
    end
    
    subgraph "Device 3"
        A4["Experts 12-15"]
    end
    
    B["Input Tokens"] --> C["Expert Selection"]
    
    C --> D["All-to-All Communication"]
    
    D --> A1
    D --> A2
    D --> A3
    D --> A4
    
    A1 --> E["All-to-All Communication"]
    A2 --> E
    A3 --> E
    A4 --> E
    
    E --> F["Weighted Combination"]
    
    F --> G["Final Output"]
```

### Implementation Details

The expert parallelism implementation has several key components:

1. **Expert Distribution**: Experts are distributed across GPUs, with each GPU hosting a subset of experts
   ```python
   self.experts = nn.ModuleList([
       (DeepseekV2MLP(...) if i >= self.ep_rank * self.experts_per_rank 
        and i < (self.ep_rank + 1) * self.experts_per_rank else None)
       for i in range(config.n_routed_experts)
   ])
   ```

2. **All-to-All Communication**: The `All2All` custom function handles the cross-device communication
   ```python
   gathered_tokens = All2All.apply(sorted_tokens, output_splits, input_splits, self.ep_group)
   ```

3. **Token Routing**: The `moe_ep` method handles token routing when expert parallelism is enabled
   ```python
   y = self.moe_ep(hidden_states, topk_idx)
   ```

The expert parallelism setup is initialized in `train_ep.py`, which:
1. Initializes parallel groups
2. Sets up model with expert parallelism
3. Configures gradient synchronization

Sources: [deepseek/modeling_deepseek.py:619-661](), [train_ep.py:49-50](), [train_ep.py:104-113]()

## MoE Integration in the DeepseekV2 Model

The MoE layers are integrated into the transformer architecture by replacing standard MLP layers in specific transformer blocks.

```mermaid
flowchart TD
    A["Input Embeddings"] --> B["Transformer Block 1<br>(Standard MLP)"]
    B --> C["Transformer Block 2<br>(Standard MLP)"]
    C --> D["..."]
    D --> E["Transformer Block N<br>(MoE Layer)"]
    E --> F["..."]
    F --> G["Transformer Block M<br>(MoE Layer)"]
    G --> H["Output Layer"]
    
    subgraph "Transformer Block with MoE"
        I["Input"] --> J["Self-Attention"]
        J --> K["Layer Norm"]
        K --> L["DeepseekV2MoE"]
        L --> M["Output"]
    end
```

The decision of whether to use an MoE layer or a standard MLP layer is made during model initialization based on layer position and configuration:

```python
self.mlp = (
    DeepseekV2MoE(config)
    if (
        config.n_routed_experts is not None
        and layer_idx >= config.first_k_dense_replace
        and layer_idx % config.moe_layer_freq == 0
    )
    else DeepseekV2MLP(config)
)
```

This allows the model to strategically place MoE layers, typically in later layers of the network where more specialized processing is beneficial.

Sources: [deepseek/modeling_deepseek.py:1203-1211]()

## Configuration Parameters

The MoE architecture is controlled by several configuration parameters:

| Parameter | Description | Default |
|-----------|-------------|---------|
| `n_routed_experts` | Number of specialist experts | Varies |
| `num_experts_per_tok` | Number of experts to route each token to | 2 |
| `n_shared_experts` | Number of shared experts | None |
| `routed_scaling_factor` | Factor to scale routing weights | 1.0 |
| `scoring_func` | Function to compute routing scores | "softmax" |
| `aux_loss_alpha` | Weight of auxiliary load balancing loss | 0.01 |
| `seq_aux` | Whether to use sequence-level auxiliary loss | False |
| `topk_method` | Method for selecting top-k experts | "greedy" |
| `n_group` | Number of expert groups for group-limited routing | Varies |
| `topk_group` | Max groups per token for group-limited routing | Varies |
| `norm_topk_prob` | Whether to normalize top-k probabilities | True |
| `moe_layer_freq` | Frequency of MoE layers in the network | Varies |
| `first_k_dense_replace` | First layer to replace with MoE | 0 |
| `moe_intermediate_size` | Hidden size for MoE experts | Varies |

Sources: [deepseek/modeling_deepseek.py:421-441](), [deepseek/modeling_deepseek.py:554-617]()

## Expert Load Balancing

An important aspect of MoE training is ensuring balanced utilization of experts. The DeepSeek implementation includes an auxiliary loss that encourages:

1. **Balance across tokens**: Each expert should receive a similar number of tokens
2. **Balance across experts**: All experts should be utilized

```mermaid
flowchart LR
    A["Expert Scores"] --> B["Top-K Selection"]
    B --> C["Compute<br>Expert Utilization"]
    C --> D["Compute<br>Auxiliary Loss"]
    
    E["Expert Load<br>Distribution"] --> F["Ideal Uniform<br>Distribution"]
    E --> D
    F --> D
    
    D --> G["Scale by<br>aux_loss_alpha"]
    
    G --> H["Add to<br>Training Loss"]
```

The auxiliary loss is implemented in two variants:
1. **Token-level**: Encourages uniform distribution of tokens across experts
2. **Sequence-level**: Considers token routing at sequence level

This loss is added to the forward pass using a special `AddAuxiliaryLoss` function that handles gradient computation:

```python
y = AddAuxiliaryLoss.apply(y, aux_loss)
```

Sources: [deepseek/modeling_deepseek.py:496-524](), [deepseek/modeling_deepseek.py:528-546]()

## Conclusion

The Mixture of Experts architecture in DeepSeek ESFT provides a powerful mechanism for scaling model capacity without proportionally increasing computational cost. It combines:

1. **Specialized processing**: Different experts handle different aspects of the input
2. **Efficient routing**: The gating mechanism directs tokens to the most appropriate experts
3. **Balanced utilization**: Load balancing ensures all experts are used effectively
4. **Distributed computation**: Expert parallelism enables efficient training across multiple GPUs

This architecture is a key component that enables the ESFT system to selectively fine-tune specific experts for particular tasks, as detailed in the [ESFT Adaptation](#4.2) document.

---

# Page: Usage Guide

# Usage Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [scripts/eval.sh](scripts/eval.sh)
- [scripts/eval_expert.sh](scripts/eval_expert.sh)
- [scripts/train.sh](scripts/train.sh)
- [scripts/train_ep.sh](scripts/train_ep.sh)

</details>



This guide provides comprehensive instructions for using the DeepSeek ESFT (Expert-Specialized Fine-Tuning) system. ESFT allows you to efficiently fine-tune Large Language Models (LLMs) with Mixture-of-Experts (MoE) architecture by selectively training only task-relevant experts, reducing computational requirements while maintaining or improving performance.

For an overview of the system architecture, see [System Architecture](#1.1). For details on the ESFT workflow, see [Workflow](#1.2).

## Installation and Setup

Before using ESFT, you need to install the required dependencies and set up the repository.

### Prerequisites

- Python 3.8+
- CUDA-compatible GPU(s)
- Git

### Step 1: Clone the Repository

```bash
git clone https://github.com/deepseek-ai/ESFT.git
cd ESFT
```

### Step 2: Install Dependencies

```bash
pip install transformers torch safetensors accelerate
```

### Step 3: Download Necessary Adapters (if using pre-trained adapters)

```bash
bash scripts/download_adapters.sh
```

Sources: [README.md:22-35]()

## ESFT Workflow

The ESFT workflow consists of four main stages:

```mermaid
flowchart LR
    A["1. Model Evaluation"] --> B["2. Expert Scoring"]
    B --> C["3. Expert Config Generation"]
    C --> D["4. Specialized Training"]
    
    subgraph "Files"
        E1["eval_multigpu.py\neval.sh"]
        E2["get_expert_scores.py\neval_expert.sh"]
        E3["generate_expert_config.py"]
        E4["train.py/train_ep.py\ntrain.sh/train_ep.sh"]
    end
    
    A --- E1
    B --- E2
    C --- E3
    D --- E4
```

Sources: [README.md:40-97](), [scripts/eval.sh:1-25](), [scripts/eval_expert.sh:1-17](), [scripts/train.sh:1-12](), [scripts/train_ep.sh:1-11]()

The following sections detail each step of this workflow.

## 1. Model Evaluation

The first step is to evaluate the base model's performance on your target dataset(s). This provides baseline metrics and helps identify which experts are important for each task.

### Using eval_multigpu.py

```bash
python eval_multigpu.py \
    --eval_datasets=translation \
    --base_model_path=deepseek-ai/ESFT-vanilla-lite \
    --adapter_dir=all_models/adapters/token \
    --output_dir=results/completions/token \
    --max_new_tokens=512 \
    --openai_api_key=YOUR_OPENAI_API_KEY \
    --eval_batch_size=2 \
    --world_size=4 \
    --gpus_per_rank=2
```

#### Key Parameters

| Parameter | Description |
|-----------|-------------|
| `--eval_datasets` | Comma-separated list of datasets to evaluate (e.g., translation,intent,summary) |
| `--base_model_path` | Path to the base model or model ID from Hugging Face Hub |
| `--adapter_dir` | Directory containing adapter models (if using) |
| `--output_dir` | Directory to save evaluation results |
| `--max_new_tokens` | Maximum number of tokens to generate for evaluation |
| `--openai_api_key` | API key for OpenAI (if using for evaluation metrics) |
| `--eval_batch_size` | Batch size for evaluation |
| `--world_size` | Number of processes for distributed evaluation |
| `--gpus_per_rank` | Number of GPUs per process |

Sources: [README.md:40-51](), [scripts/eval.sh:1-25]()

## 2. Expert Scoring

After evaluation, the next step is to calculate scores for each expert to determine which ones are relevant for your task.

### Using get_expert_scores.py

```bash
python scripts/expert/get_expert_scores.py \
    --eval_dataset=translation \
    --base_model_path=deepseek-ai/ESFT-vanilla-lite \
    --output_dir=results/expert_scores/translation \
    --n_sample_tokens=131072 \
    --world_size=4 \
    --gpus_per_rank=2
```

#### Key Parameters

| Parameter | Description |
|-----------|-------------|
| `--eval_dataset` | Dataset to evaluate experts on |
| `--base_model_path` | Path to the base model or model ID from Hugging Face Hub |
| `--output_dir` | Directory to save expert scores |
| `--n_sample_tokens` | Number of tokens to sample for expert scoring |
| `--world_size` | Number of processes for distributed scoring |
| `--gpus_per_rank` | Number of GPUs per process |

Sources: [README.md:54-65](), [scripts/eval_expert.sh:1-7]()

## 3. Expert Configuration Generation

Using the expert scores, generate a configuration that specifies which experts to train and which to freeze.

### Using generate_expert_config.py

```bash
python scripts/expert/generate_expert_config.py \
    --eval_datasets=intent,summary,law,translation \
    --expert_scores_dir=results/expert_scores \
    --output_dir=results/expert_configs \
    --score_function=token \
    --top_p=0.2
```

#### Key Parameters

| Parameter | Description |
|-----------|-------------|
| `--eval_datasets` | Comma-separated list of datasets to generate configs for |
| `--expert_scores_dir` | Directory containing expert scores |
| `--output_dir` | Directory to save generated expert configurations |
| `--score_function` | Scoring function to use (e.g., token) |
| `--top_p` | Proportion of top experts to select for training |
| `--train_shared_experts` | Flag to train shared experts (optional) |
| `--train_non_expert_modules` | Flag to train non-expert modules (optional) |

Sources: [README.md:67-77](), [scripts/eval_expert.sh:9-17]()

## 4. Training with Selected Experts

The final step is to train the model with the selected experts based on the generated configuration.

```mermaid
flowchart TD
    subgraph "Training Options"
        A["Standard Training\n(train.py)"] 
        B["Expert Parallel Training\n(train_ep.py)"]
    end
    
    C["Expert Config\nJSON"] --> A
    C --> B
    
    D["Base Model"] --> A
    D --> B
    
    E["Training Dataset"] --> A
    E --> B
    
    F["Training Config\n(configs/base.yaml)"] --> A
    F --> B
    
    A --> G["Fine-tuned Model"]
    B --> G
```

Sources: [README.md:79-97](), [scripts/train.sh:1-12](), [scripts/train_ep.sh:1-11]()

### Standard Training (Single GPU or Data Parallel)

Use `train.py` for training on a single GPU or with traditional data parallelism:

```bash
python train.py \
    --base_model_path=deepseek-ai/ESFT-vanilla-lite \
    --expert_config=results/expert_configs/translation.json \
    --train_dataset=translation \
    --train_config=configs/base.yaml \
    --output_dir=results/checkpoints/translation
```

Sources: [README.md:79-89](), [scripts/train.sh:1-12]()

### Expert Parallel Training (Multi-GPU)

For distributed training optimized for MoE models, use `train_ep.py` with `torchrun`:

```bash
torchrun --nproc-per-node=8 train_ep.py \
    --base_model_path=deepseek-ai/ESFT-vanilla-lite \
    --expert_config=results/expert_configs/translation.json \
    --train_dataset=translation \
    --train_config=configs/base.yaml \
    --output_dir=results/checkpoints/translation
```

Sources: [README.md:90-97](), [scripts/train_ep.sh:1-11]()

#### Key Training Parameters

| Parameter | Description |
|-----------|-------------|
| `--base_model_path` | Path to the base model or model ID from Hugging Face Hub |
| `--expert_config` | Path to the generated expert configuration JSON |
| `--train_dataset` | Dataset to train on |
| `--train_config` | Path to training configuration file |
| `--output_dir` | Directory to save model checkpoints |
| `--nproc-per-node` | Number of GPUs to use (for torchrun) |

## Example End-to-End Workflow

Here's a complete example workflow for fine-tuning a model on translation tasks:

```bash
# 1. Evaluate the base model on translation dataset
python eval_multigpu.py \
    --eval_datasets=translation \
    --base_model_path=deepseek-ai/ESFT-vanilla-lite \
    --output_dir=results/completions/baseline \
    --max_new_tokens=512 \
    --world_size=4 \
    --gpus_per_rank=2

# 2. Calculate expert scores
python scripts/expert/get_expert_scores.py \
    --eval_dataset=translation \
    --base_model_path=deepseek-ai/ESFT-vanilla-lite \
    --output_dir=results/expert_scores/translation \
    --n_sample_tokens=131072 \
    --world_size=4 \
    --gpus_per_rank=2

# 3. Generate expert configuration
python scripts/expert/generate_expert_config.py \
    --eval_datasets=translation \
    --expert_scores_dir=results/expert_scores \
    --output_dir=results/expert_configs \
    --score_function=token \
    --top_p=0.2

# 4. Train the model with expert parallelism
torchrun --nproc-per-node=8 train_ep.py \
    --base_model_path=deepseek-ai/ESFT-vanilla-lite \
    --expert_config=results/expert_configs/translation.json \
    --train_dataset=translation \
    --train_config=configs/base.yaml \
    --output_dir=results/checkpoints/translation

# 5. Evaluate the fine-tuned model
python eval_multigpu.py \
    --eval_datasets=translation \
    --base_model_path=results/checkpoints/translation \
    --output_dir=results/completions/fine_tuned \
    --max_new_tokens=512 \
    --world_size=4 \
    --gpus_per_rank=2
```

## Data Preparation

The ESFT system expects data to be in specific formats for different tasks. For custom datasets, you'll need to prepare your data according to these formats.

Common data formats include:

1. **Translation**: Source text and target translation pairs
2. **Summarization**: Documents and their summaries
3. **Intent Classification**: Utterances and their corresponding intents
4. **Legal Analysis**: Legal documents and their interpretations

For detailed information on data preparation, see [Data Preparation](#5.2).

## Advanced Configuration

### Expert Configuration Options

The expert configuration JSON generated by `generate_expert_config.py` controls which experts are trained. You can modify this file to manually adjust which experts are enabled:

```json
{
  "train_non_expert_modules": false,
  "train_shared_experts": false,
  "experts": {
    "decoder_layers.0.mlp.experts": [0, 1, 4, 7],
    "decoder_layers.1.mlp.experts": [2, 3, 5],
    ...
  }
}
```

### Training Configuration

The training configuration YAML file (e.g., `configs/base.yaml`) controls training hyperparameters. Key parameters include:

- Learning rate and schedule
- Batch size
- Number of training steps
- Weight decay
- Gradient clipping
- Mixed precision settings

For detailed information on training configuration options, see [Training Configuration](#3.3).

## Troubleshooting

### Common Issues

1. **Out of Memory Errors**: Reduce batch size, use expert parallelism, or distribute across more GPUs
2. **Slow Training**: Verify GPU utilization, optimize data loading, or adjust precision settings
3. **Poor Performance**: Check expert selection parameters, adjust training hyperparameters

### Logging and Debugging

The system logs information to the console and outputs files in the specified directories. Check these logs for errors and warnings.

## Command Reference Summary

| Script | Purpose | Key Parameters |
|--------|---------|----------------|
| `eval_multigpu.py` | Evaluate model performance | `--eval_datasets`, `--base_model_path`, `--output_dir` |
| `get_expert_scores.py` | Calculate expert scores | `--eval_dataset`, `--base_model_path`, `--output_dir` |
| `generate_expert_config.py` | Generate expert configuration | `--eval_datasets`, `--expert_scores_dir`, `--score_function`, `--top_p` |
| `train.py` | Standard training | `--base_model_path`, `--expert_config`, `--train_dataset`, `--train_config` |
| `train_ep.py` | Expert parallel training | Same as `train.py`, used with `torchrun` |

Sources: [README.md:40-97]()

---

# Page: Command-line Tools

# Command-line Tools

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [scripts/eval.sh](scripts/eval.sh)
- [scripts/eval_expert.sh](scripts/eval_expert.sh)
- [scripts/train.sh](scripts/train.sh)
- [scripts/train_ep.sh](scripts/train_ep.sh)

</details>



This page documents all the command-line tools available in the DeepSeek ESFT system, their parameters, and example usage. These tools are designed to help users evaluate models, calculate expert scores, generate expert configurations, and train models with the ESFT approach. For information about data preparation for these tools, see [Data Preparation](#5.2).

## Overview of Command-line Tools

The ESFT system provides several command-line tools that work together to implement the Expert-Specialized Fine-Tuning workflow:

```mermaid
flowchart LR
    A["eval_multigpu.py"] --> B["get_expert_scores.py"]
    B --> C["generate_expert_config.py"]
    C --> D1["train.py"]
    C --> D2["train_ep.py"]
    
    classDef scripts fill:none,stroke:#333
    class A,B,C,D1,D2 scripts
```

Sources: [README.md:40-97]()

## Evaluation Tools

### eval_multigpu.py

This script evaluates the performance of the model on various datasets using multiple GPUs in parallel.

#### Parameters

| Parameter | Description | Default | Required |
|-----------|-------------|---------|----------|
| `--eval_datasets` | Comma-separated list of datasets to evaluate | None | Yes |
| `--base_model_path` | Path to the base model | None | Yes |
| `--adapter_dir` | Directory containing model adapters | None | No |
| `--output_dir` | Directory to save evaluation results | None | Yes |
| `--max_new_tokens` | Maximum number of new tokens to generate | 512 | No |
| `--openai_api_key` | OpenAI API key for evaluation | None | Yes |
| `--eval_batch_size` | Batch size for evaluation | 2 | No |
| `--world_size` | Number of processes for distributed evaluation | 4 | No |
| `--gpus_per_rank` | Number of GPUs per process | 2 | No |

#### Example Usage

```bash
python eval_multigpu.py \
    --eval_datasets=translation \
    --base_model_path=deepseek-ai/ESFT-vanilla-lite \
    --adapter_dir=all_models/adapters/token \
    --output_dir=results/completions/token \
    --max_new_tokens=512 \
    --openai_api_key=YOUR_OPENAI_API_KEY \
    --eval_batch_size=2 \
    --world_size=4 \
    --gpus_per_rank=2
```

Sources: [README.md:40-51](), [scripts/eval.sh:4-13]()

## Expert Selection Tools

### get_expert_scores.py

This script calculates scores for each expert in a mixture-of-experts model based on their contribution to the model's performance on specific tasks.

#### Parameters

| Parameter | Description | Default | Required |
|-----------|-------------|---------|----------|
| `--eval_dataset` | Dataset to evaluate | None | Yes |
| `--base_model_path` | Path to the base model | None | Yes |
| `--output_dir` | Directory to save expert scores | None | Yes |
| `--n_sample_tokens` | Number of tokens to sample for scoring | 131072 | No |
| `--world_size` | Number of processes for distributed scoring | 4 | No |
| `--gpus_per_rank` | Number of GPUs per process | 2 | No |

#### Example Usage

```bash
python scripts/expert/get_expert_scores.py \
    --eval_dataset=translation \
    --base_model_path=deepseek-ai/ESFT-vanilla-lite \
    --output_dir=results/expert_scores/translation \
    --n_sample_tokens=131072 \
    --world_size=4 \
    --gpus_per_rank=2
```

Sources: [README.md:54-65](), [scripts/eval_expert.sh:1-7]()

### generate_expert_config.py

This script analyzes expert scores and generates a configuration file that determines which experts should be fine-tuned for specific tasks.

#### Parameters

| Parameter | Description | Default | Required |
|-----------|-------------|---------|----------|
| `--eval_datasets` | Comma-separated list of evaluation datasets | None | Yes |
| `--expert_scores_dir` | Directory containing expert scores | None | Yes |
| `--output_dir` | Directory to save generated configurations | None | Yes |
| `--score_function` | Scoring function to use (e.g., token) | token | No |
| `--top_p` | Proportion of top experts to select | 0.2 | No |
| `--train_shared_experts` | Flag to train shared experts | False | No |
| `--train_non_expert_modules` | Flag to train non-expert modules | False | No |

#### Example Usage

```bash
python scripts/expert/generate_expert_config.py \
    --eval_datasets=intent,summary,law,translation \
    --expert_scores_dir=results/expert_scores \
    --output_dir=results/expert_configs \
    --score_function=token \
    --top_p=0.2
```

Sources: [README.md:67-77](), [scripts/eval_expert.sh:9-16]()

## Training Tools

The ESFT system provides two training tools: `train.py` for standard training and `train_ep.py` for training with expert parallelism.

```mermaid
flowchart TD
    A["generate_expert_config.py
    (expert_config.json)"] --> B["Training Process"]
    
    subgraph "Training Options"
        B --> C1["train.py
        (Single GPU or
        Standard Multi-GPU)"]
        
        B --> C2["train_ep.py
        (Expert Parallelism
        Multi-GPU)"]
    end
    
    D["Data Sources"] --> B
    E["Configuration Files"] --> B
    
    C1 --> F["Trained Model
    Checkpoints"]
    C2 --> F
```

Sources: [README.md:79-97](), [scripts/train.sh:1-12](), [scripts/train_ep.sh:1-11]()

### train.py

This script performs standard training of a model with the ESFT approach. It is suitable for single-GPU or standard multi-GPU training.

#### Parameters

| Parameter | Description | Default | Required |
|-----------|-------------|---------|----------|
| `--base_model_path` | Path to the base model | None | Yes |
| `--expert_config` | Path to the expert configuration JSON file | None | Yes |
| `--train_dataset` | Dataset to use for training | None | Yes |
| `--train_config` | Path to training configuration YAML file | None | Yes |
| `--output_dir` | Directory to save trained model checkpoints | None | Yes |

#### Example Usage

```bash
python train.py \
    --base_model_path=deepseek-ai/ESFT-vanilla-lite \
    --expert_config=results/expert_configs/translation.json \
    --train_dataset=translation \
    --train_config=configs/base.yaml \
    --output_dir=results/checkpoints/translation
```

Sources: [README.md:80-89](), [scripts/train.sh:7-12]()

### train_ep.py

This script performs training with expert parallelism, which has been optimized for multi-GPU training. It distributes experts across multiple GPUs for more efficient training of large models.

#### Parameters

| Parameter | Description | Default | Required |
|-----------|-------------|---------|----------|
| `--base_model_path` | Path to the base model | None | Yes |
| `--expert_config` | Path to the expert configuration JSON file | None | Yes |
| `--train_dataset` | Dataset to use for training | None | Yes |
| `--train_config` | Path to training configuration YAML file | None | Yes |
| `--output_dir` | Directory to save trained model checkpoints | None | Yes |

#### Example Usage

```bash
torchrun --nproc-per-node=8 train_ep.py \
    --base_model_path=deepseek-ai/ESFT-vanilla-lite \
    --expert_config=results/expert_configs/translation.json \
    --train_dataset=translation \
    --train_config=configs/base.yaml \
    --output_dir=results/checkpoints/translation
```

Sources: [README.md:90-97](), [scripts/train_ep.sh:6-11]()

## Complete ESFT Workflow

The following diagram illustrates the complete workflow of using the command-line tools in sequence to implement the ESFT approach:

```mermaid
flowchart TD
    subgraph "Step 1: Evaluation"
        A["eval_multigpu.py"] --> A1["Evaluation Results
        (results/completions/)"]
    end
    
    subgraph "Step 2: Expert Selection"
        B["get_expert_scores.py"] --> B1["Expert Scores
        (results/expert_scores/)"]
        B1 --> C["generate_expert_config.py"]
        C --> C1["Expert Configuration
        (results/expert_configs/*.json)"]
    end
    
    subgraph "Step 3: Training"
        D1["train.py (Standard)"]
        D2["train_ep.py (Expert Parallel)"]
        C1 --> D1
        C1 --> D2
        D1 --> E["Trained Model Checkpoints
        (results/checkpoints/)"]
        D2 --> E
    end
    
    A1 --> B
```

Sources: [README.md:40-97](), [scripts/eval.sh:4-13](), [scripts/eval_expert.sh:1-16](), [scripts/train.sh:7-12](), [scripts/train_ep.sh:6-11]()

## Script Wrappers

The ESFT system provides shell script wrappers for all main Python tools to simplify their usage.

| Script | Purpose | Related Python Tool |
|--------|---------|---------------------|
| `scripts/eval.sh` | Evaluate model performance | `eval_multigpu.py` |
| `scripts/eval_expert.sh` | Calculate expert scores and generate configurations | `get_expert_scores.py`, `generate_expert_config.py` |
| `scripts/train.sh` | Train model with standard approach | `train.py` |
| `scripts/train_ep.sh` | Train model with expert parallelism | `train_ep.py` |

Sources: [scripts/eval.sh:1-25](), [scripts/eval_expert.sh:1-17](), [scripts/train.sh:1-12](), [scripts/train_ep.sh:1-11]()

## Environment Variables

Some command-line tools rely on specific environment variables:

| Variable | Description | Used By |
|----------|-------------|---------|
| `TOKENIZERS_PARALLELISM` | Controls parallelism in tokenizers | All training scripts |

Example:
```bash
export TOKENIZERS_PARALLELISM=false
```

Sources: [scripts/train.sh:2](), [scripts/train_ep.sh:2]()

## Tool Dependencies and Data Flow

```mermaid
flowchart TD
    A1["Base Model
    (deepseek-ai/ESFT-vanilla-lite)"] --> B["eval_multigpu.py"]
    A2["Evaluation Dataset"] --> B
    
    B --> C["Evaluation Results
    (.jsonl files)"]
    
    C --> D["get_expert_scores.py"]
    A1 --> D
    
    D --> E["Expert Scores
    (.json files)"]
    
    E --> F["generate_expert_config.py"]
    
    F --> G["Expert Configuration
    (expert_config.json)"]
    
    G --> H1["train.py"]
    G --> H2["train_ep.py"]
    
    A1 --> H1
    A1 --> H2
    
    I["Training Dataset"] --> H1
    I --> H2
    
    J["Training Config
    (configs/base.yaml)"] --> H1
    J --> H2
    
    H1 --> K["Trained Model Checkpoints"]
    H2 --> K
```

Sources: [README.md:40-97](), [scripts/eval.sh:4-13](), [scripts/eval_expert.sh:1-16](), [scripts/train.sh:7-12](), [scripts/train_ep.sh:6-11]()

---

# Page: Data Preparation

# Data Preparation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [train.py](train.py)
- [utils.py](utils.py)

</details>



This page documents the data preparation process for the ESFT (Expert Selection for Fine-Tuning) system, explaining how to format, process, and prepare datasets for training and evaluation. For information about the training process itself, see [Standard Training Pipeline](#3.1) and [Expert Parallelism Training](#3.2).

## Input Data Format Requirements

The ESFT system expects input data in a specific format that follows a conversational structure compatible with instruction tuning.

```mermaid
flowchart LR
    A["Raw Data"] --> B["JSONL Format"]
    B --> C["Conversation Structure"]
    C --> D["Training Ready Data"]
    
    subgraph "JSONL File Structure"
        E1["{JSON object}"]
        E2["{JSON object}"]
        E3["..."]
    end
    
    subgraph "Conversation Object"
        F1["messages: [
            {role: user, content: text},
            {role: assistant, content: text},
            ...
        ]"]
    end
    
    B --- E1
    B --- E2
    B --- E3
    C --- F1
```

Sources: [train.py:47-49](), [utils.py:17-44]()

### Dataset Requirements

1. **File Format**: Data must be stored in JSONL files (one JSON object per line)
2. **Object Structure**: Each JSON object must have a `messages` field containing an array of conversation turns
3. **Message Format**: Each message in the array must have:
   - `role`: Either "user" or "assistant"
   - `content`: The text content of the message

Example JSONL entry:
```json
{"messages": [{"role": "user", "content": "What is machine learning?"}, {"role": "assistant", "content": "Machine learning is a subset of artificial intelligence..."}]}
```

## Data Preparation Workflow

The diagram below illustrates the complete data preparation workflow in the ESFT system:

```mermaid
flowchart TD
    A["Input JSONL File"] --> B["Parse JSON"]
    B --> C["Format Conversations"]
    C --> D["Tokenize Text"]
    D --> E["Create Input IDs & Target IDs"]
    E --> F["Padding & Concatenation"]
    F --> G["Create TensorDataset"]
    G --> H["Split Training/Validation"]
    
    subgraph "get_formatted_input_and_target"
        C
        D
        E
    end
    
    subgraph "get_examples_from_buffer_pad"
        F
    end
```

Sources: [train.py:45-57](), [utils.py:17-76]()

## Conversion Process Details

### 1. Formatting Conversations

The system formats each conversation using specific templates:
- User messages: `User: {input}\n\n`
- Assistant prompts: `Assistant:`
- Assistant responses: ` {input}` (note the leading space)

This formatting is handled by the `get_formatted_question` and `get_formatted_answer` functions.

```mermaid
flowchart LR
    A["Message Object"] --> B{"Role?"}
    B -->|"user"| C["Format as User Message"]
    B -->|"assistant"| D["Format as Assistant Response"]
    C --> E["Tokenize"]
    D --> E
    E --> F["Generate Input/Target IDs"]
    
    subgraph "Input IDs"
        G["All tokens visible to model"]
    end
    
    subgraph "Target IDs"
        H["Only assistant tokens for loss"]
        I["User tokens masked with -100"]
    end
    
    F --> G
    F --> H
    F --> I
```

Sources: [utils.py:7-16](), [utils.py:17-44]()

### 2. Tokenization and Target Creation

The `get_formatted_input_and_target` function handles:
1. Converting messages to formatted text
2. Tokenizing the text using the model's tokenizer
3. Creating two parallel sequences:
   - `input_ids`: All tokens that the model sees during inference
   - `target_ids`: Tokens used for loss calculation, with user prompts masked with `-100`

This masking ensures the model is only trained to predict the assistant's responses, not to reproduce the user's prompts.

### 3. Sequence Handling and Padding

The `get_examples_from_buffer_pad` function prepares the tokenized sequences for training:

1. Handles examples that exceed the maximum sequence length
2. Optionally concatenates examples (controlled by `random_concat_ratio`)
3. Pads shorter sequences to the required length
4. Converts the processed data into PyTorch tensors

```mermaid
flowchart TD
    A["Buffer of Input/Target Pairs"] --> B["Process Each Example"]
    B --> C{"Example > Max Length?"}
    C -->|"Yes"| D["Truncate Example"]
    C -->|"No"| E["Keep Full Example"]
    D --> F{"Random < concat_ratio?"}
    E --> F
    F -->|"Yes"| G["Concatenate with Previous"]
    F -->|"No"| H["Keep Separate"]
    G --> I["Add to Current Sequence"]
    H --> I
    I --> J{"Current Sequence = Max Length?"}
    J -->|"Yes"| K["Add to Final Tensors"]
    J -->|"No"| L["Continue Adding Examples"]
    L --> B
    K --> M["Pad Any Remaining Sequences"]
    M --> N["Return Tensor Dataset"]
```

Sources: [utils.py:47-76](), [train.py:54-57]()

## Dataset Creation and Splitting

After processing, the system:

1. Creates a TensorDataset from input_ids and labels
2. Splits the dataset into training (98%) and validation (2%) sets
3. Uses the validation set to monitor training progress and prevent overfitting

```python
dataset = TensorDataset(concated_examples['input_ids'], concated_examples['labels'])
train_dataset, valid_dataset = torch.utils.data.random_split(dataset, 
    [int(len(dataset) * 0.98), len(dataset) - int(len(dataset) * 0.98)])
```

Sources: [train.py:56-57]()

## Data Collation During Training

During training, a custom data collator handles batching:

```mermaid
flowchart LR
    A["Batch of Examples"] --> B["Data Collator"]
    B --> C["Stack Input IDs"]
    B --> D["Stack Labels"]
    C --> E["Return Dictionary"]
    D --> E
    E --> F["Pass to Model"]
```

The collator stacks input_ids and labels from multiple examples into batches suitable for model training.

Sources: [train.py:87-90]()

## Key Configuration Parameters

Several parameters affect data preparation:

| Parameter | Description | Default | Source |
|-----------|-------------|---------|--------|
| `seq_length` | Maximum sequence length for model inputs | From config | [train.py:52]() |
| `random_concat_ratio` | Probability of concatenating examples | From config | [train.py:53]() |
| `IGNORE_TOKEN_ID` | Token ID used for masking (usually -100) | -100 | [utils.py:17]() |

## Integration with Training Pipeline

The prepared data integrates with the training pipeline through the Hugging Face Trainer API, which handles batching, optimization, and model updates.

```mermaid
flowchart TD
    A["Data Preparation"] --> B["TensorDataset"]
    B --> C["DataLoader"]
    C --> D["Trainer"]
    D --> E["Model Training"]
    
    subgraph "Data Components"
        A
        B
        C
    end
    
    subgraph "Training Components"
        D
        E
    end
```

Sources: [train.py:96-103]()

## Example Usage

When running the training script, you specify the path to your training dataset:

```bash
python train.py --base_model_path /path/to/model --expert_config expert_config.json --train_dataset your_dataset --output_dir output --train_config config.yaml
```

The system will:
1. Load the dataset from `datasets/train/your_dataset.jsonl`
2. Process it according to the workflow described above
3. Feed the processed data to the training loop

Sources: [train.py:19-29](), [train.py:47]()

---

# Page: Example Workflows

# Example Workflows

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [scripts/eval_expert.sh](scripts/eval_expert.sh)
- [scripts/train_ep.sh](scripts/train_ep.sh)

</details>



This page provides comprehensive, end-to-end examples of using the ESFT (Expert-Specialized Fine-Tuning) system for different tasks. These examples demonstrate the complete process from model evaluation to fine-tuning with task-specific expert selection. For information about individual command-line tools, see [Command-line Tools](#5.1), and for data preparation guidelines, see [Data Preparation](#5.2).

## End-to-End ESFT Workflow

The ESFT workflow consists of four main stages:

1. **Model Evaluation**: Evaluate the base model's performance on target tasks
2. **Expert Scoring**: Calculate importance scores for each expert in the model
3. **Expert Configuration Generation**: Create a configuration that selects which experts to fine-tune
4. **Specialized Training**: Fine-tune the model using only the selected experts

```mermaid
flowchart LR
    A["Base MoE Model"] --> B["1. Evaluation"]
    B --> C["2. Expert Scoring"]
    C --> D["3. Expert Configuration"]
    D --> E["4. Specialized Training"]
    E --> F["Fine-tuned Model"]
    
    subgraph "Scripts"
        B1["eval_multigpu.py\neval.sh"]
        C1["get_expert_scores.py\neval_expert.sh"]
        D1["generate_expert_config.py"]
        E1["train.py / train_ep.py\ntrain.sh / train_ep.sh"]
    end
    
    B -.uses.-> B1
    C -.uses.-> C1
    D -.uses.-> D1
    E -.uses.-> E1
    
    G["Dataset"] --> B
    G --> E
```

Sources: [README.md:38-97]()

## Example 1: Single Task (Translation) Workflow

This example demonstrates fine-tuning a model specifically for a translation task.

### Step 1: Evaluate Base Model Performance

First, evaluate the base model's performance on the translation task to establish a baseline:

```bash
python eval_multigpu.py \
    --eval_dataset=translation \
    --base_model_path=deepseek-ai/ESFT-vanilla-lite \
    --output_path=results/completions/translation.jsonl
```

Sources: [README.md:40-51]()

### Step 2: Calculate Expert Scores

Next, calculate scores for each expert to determine their importance for the translation task:

```bash
python scripts/expert/get_expert_scores.py \
    --eval_dataset=translation \
    --base_model_path=deepseek-ai/ESFT-vanilla-lite \
    --output_dir=results/expert_scores/translation \
    --n_sample_tokens=131072 \
    --world_size=4 \
    --gpus_per_rank=2
```

This command will:
- Sample tokens from the translation dataset
- Calculate importance scores for each expert based on their activation patterns
- Output the scores to the specified directory

Sources: [README.md:54-65](), [scripts/eval_expert.sh:1-7]()

### Step 3: Generate Expert Configuration

Generate a configuration file that specifies which experts to fine-tune based on the scores:

```bash
python scripts/expert/generate_expert_config.py \
    --eval_datasets=translation \
    --expert_scores_dir=results/expert_scores \
    --output_dir=results/expert_configs \
    --score_function=token \
    --top_p=0.2
```

This creates an expert configuration file (`translation.json`) that selects approximately the top 20% of experts most relevant to the translation task.

Sources: [README.md:67-77](), [scripts/eval_expert.sh:9-14]()

### Step 4: Fine-tune with Expert Parallelism

Finally, fine-tune the model using expert parallelism for efficient multi-GPU training:

```bash
torchrun --nproc-per-node=8 train_ep.py \
    --base_model_path=deepseek-ai/ESFT-vanilla-lite \
    --expert_config=results/expert_configs/translation.json \
    --train_dataset=translation \
    --train_config=configs/base.yaml \
    --output_dir=results/checkpoints/translation
```

This command:
- Loads the base model
- Applies the expert configuration to train only translation-relevant experts
- Distributes experts across 8 GPUs using expert parallelism
- Saves the fine-tuned model to the output directory

Sources: [README.md:79-97](), [scripts/train_ep.sh:1-11]()

```mermaid
sequenceDiagram
    participant User
    participant Eval as eval_multigpu.py
    participant Score as get_expert_scores.py
    participant Config as generate_expert_config.py
    participant Train as train_ep.py
    
    User->>Eval: Run evaluation on translation dataset
    Eval-->>User: Return evaluation results
    
    User->>Score: Calculate expert scores for translation
    Score-->>User: Generate expert scores
    
    User->>Config: Create expert config with top 20% experts
    Config-->>User: Generate translation.json config
    
    User->>Train: Fine-tune model with selected experts
    Train-->>User: Return fine-tuned translation model
```

Sources: [README.md:40-97](), [scripts/train_ep.sh:1-11](), [scripts/eval_expert.sh:1-14]()

## Example 2: Multi-Task Workflow

This example demonstrates how to evaluate and fine-tune models for multiple tasks in parallel.

### Step a: Generate Expert Scores for Multiple Tasks

Calculate expert scores for multiple tasks:

```bash
# For intent classification
python scripts/expert/get_expert_scores.py \
    --eval_dataset=intent \
    --base_model_path=deepseek-ai/ESFT-vanilla-lite \
    --output_dir=results/expert_scores/intent \
    --n_sample_tokens=131072 \
    --world_size=4 \
    --gpus_per_rank=2

# For summarization
python scripts/expert/get_expert_scores.py \
    --eval_dataset=summary \
    --base_model_path=deepseek-ai/ESFT-vanilla-lite \
    --output_dir=results/expert_scores/summary \
    --n_sample_tokens=131072 \
    --world_size=4 \
    --gpus_per_rank=2

# Additional tasks...
```

### Step b: Generate Expert Configurations for All Tasks

Generate expert configurations for all tasks with a single command:

```bash
python scripts/expert/generate_expert_config.py \
    --eval_datasets=intent,summary,law,translation \
    --expert_scores_dir=results/expert_scores \
    --output_dir=results/expert_configs \
    --score_function=token \
    --top_p=0.2
```

This will create separate configuration files for each task (`intent.json`, `summary.json`, etc.).

Sources: [scripts/eval_expert.sh:9-14]()

### Step c: Fine-tune Models for Each Task

Fine-tune separate models for each task:

```bash
# For intent classification (using standard training)
python train.py \
    --base_model_path=deepseek-ai/ESFT-vanilla-lite \
    --expert_config=results/expert_configs/intent.json \
    --train_dataset=intent \
    --train_config=configs/base.yaml \
    --output_dir=results/checkpoints/intent

# For summarization (using expert parallelism)
torchrun --nproc-per-node=8 train_ep.py \
    --base_model_path=deepseek-ai/ESFT-vanilla-lite \
    --expert_config=results/expert_configs/summary.json \
    --train_dataset=summary \
    --train_config=configs/base.yaml \
    --output_dir=results/checkpoints/summary
```

Sources: [README.md:83-96]()

```mermaid
flowchart TD
    A["Base MoE Model"] --> B["Expert Scoring"]
    
    B --> C1["Intent Expert Scores"]
    B --> C2["Summary Expert Scores"]
    B --> C3["Law Expert Scores"]
    B --> C4["Translation Expert Scores"]
    
    C1 --> D1["Intent Expert Config"]
    C2 --> D2["Summary Expert Config"]
    C3 --> D3["Law Expert Config"]
    C4 --> D4["Translation Expert Config"]
    
    D1 --> E1["Intent Model Training"]
    D2 --> E2["Summary Model Training"]
    D3 --> E3["Law Model Training"]
    D4 --> E4["Translation Model Training"]
    
    E1 --> F1["Intent-Specialized Model"]
    E2 --> F2["Summary-Specialized Model"]
    E3 --> F3["Law-Specialized Model"]
    E4 --> F4["Translation-Specialized Model"]
    
    subgraph "Key Files"
        G1["get_expert_scores.py"]
        G2["generate_expert_config.py"]
        G3["train.py / train_ep.py"]
    end
    
    B -.uses.-> G1
    D1 -.generated by.-> G2
    D2 -.generated by.-> G2
    D3 -.generated by.-> G2
    D4 -.generated by.-> G2
    E1 -.uses.-> G3
    E2 -.uses.-> G3
    E3 -.uses.-> G3
    E4 -.uses.-> G3
```

Sources: [README.md:40-97](), [scripts/eval_expert.sh:1-14]()

## Advanced Usage Examples

### Training Shared Experts

In some cases, you might want to train shared experts in addition to task-specific experts. This can be enabled using the `--train_shared_experts` flag:

```bash
python scripts/expert/generate_expert_config.py \
    --eval_datasets=translation \
    --expert_scores_dir=results/expert_scores \
    --output_dir=results/expert_configs \
    --score_function=token \
    --top_p=0.2 \
    --train_shared_experts
```

Sources: [scripts/eval_expert.sh:15]()

### Training Non-Expert Modules

To train additional non-expert modules along with the selected experts, use the `--train_non_expert_modules` flag:

```bash
python scripts/expert/generate_expert_config.py \
    --eval_datasets=translation \
    --expert_scores_dir=results/expert_scores \
    --output_dir=results/expert_configs \
    --score_function=token \
    --top_p=0.2 \
    --train_non_expert_modules
```

Sources: [scripts/eval_expert.sh:16]()

### Customizing Expert Selection with Different Score Functions

ESFT supports different expert scoring functions to optimize for different use cases:

```bash
# Using average token score (default)
python scripts/expert/generate_expert_config.py \
    --eval_datasets=translation \
    --expert_scores_dir=results/expert_scores \
    --output_dir=results/expert_configs \
    --score_function=token \
    --top_p=0.2

# Alternative scoring functions
python scripts/expert/generate_expert_config.py \
    --eval_datasets=translation \
    --expert_scores_dir=results/expert_scores \
    --output_dir=results/expert_configs \
    --score_function=frequency \  # Based on activation frequency
    --top_p=0.2
```

### Complete End-to-End Workflow Script

Here's a complete bash script that demonstrates the entire ESFT workflow for a translation task:

```bash
#!/bin/bash

# Set variables
BASE_MODEL="deepseek-ai/ESFT-vanilla-lite"
TASK="translation"
OUTPUT_BASE="results"

# 1. Evaluate base model
python eval_multigpu.py \
    --eval_dataset=${TASK} \
    --base_model_path=${BASE_MODEL} \
    --output_path=${OUTPUT_BASE}/completions/${TASK}.jsonl

# 2. Calculate expert scores
python scripts/expert/get_expert_scores.py \
    --eval_dataset=${TASK} \
    --base_model_path=${BASE_MODEL} \
    --output_dir=${OUTPUT_BASE}/expert_scores/${TASK} \
    --n_sample_tokens=131072 \
    --world_size=4 \
    --gpus_per_rank=2

# 3. Generate expert configuration
python scripts/expert/generate_expert_config.py \
    --eval_datasets=${TASK} \
    --expert_scores_dir=${OUTPUT_BASE}/expert_scores \
    --output_dir=${OUTPUT_BASE}/expert_configs \
    --score_function=token \
    --top_p=0.2

# 4. Fine-tune with expert parallelism
torchrun --nproc-per-node=8 train_ep.py \
    --base_model_path=${BASE_MODEL} \
    --expert_config=${OUTPUT_BASE}/expert_configs/${TASK}.json \
    --train_dataset=${TASK} \
    --train_config=configs/base.yaml \
    --output_dir=${OUTPUT_BASE}/checkpoints/${TASK}

# 5. Evaluate fine-tuned model
python eval_multigpu.py \
    --eval_dataset=${TASK} \
    --base_model_path=${OUTPUT_BASE}/checkpoints/${TASK} \
    --output_path=${OUTPUT_BASE}/completions/${TASK}_finetuned.jsonl
```

This script demonstrates a complete workflow from evaluation to fine-tuning and final evaluation of the specialized model.

Sources: [README.md:40-97](), [scripts/train_ep.sh:1-11](), [scripts/eval_expert.sh:1-14]()