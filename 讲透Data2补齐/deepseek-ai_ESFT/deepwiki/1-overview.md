<!-- source: DeepWiki mcp.deepwiki.com · repo deepseek-ai/ESFT · page 1 Overview · fetched 2026-11-22 -->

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

