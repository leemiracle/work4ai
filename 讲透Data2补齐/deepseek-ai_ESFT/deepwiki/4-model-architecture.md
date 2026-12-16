<!-- source: DeepWiki mcp.deepwiki.com · repo deepseek-ai/ESFT · page 4 Model Architecture · fetched 2026-11-22 -->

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

