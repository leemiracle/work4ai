<!-- source: DeepWiki mcp.deepwiki.com · repo Agent-RL/ReCall · page 5 Model Implementation · fetched 2026-12-07 -->

# Model Implementation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/verl/models/llama/megatron/modeling_llama_megatron.py](src/verl/models/llama/megatron/modeling_llama_megatron.py)
- [src/verl/models/registry.py](src/verl/models/registry.py)

</details>



## Purpose and Scope

The Model Implementation in ReCall provides detailed documentation of the parallelized language model classes, their architectures, and component interfaces. This document focuses on the concrete implementations of LLaMA models with Megatron-style parallelization, including standard, RmPad, and pipeline parallel variants.

For information about the training framework that uses these models, see [Training Framework](#4).

## Model Architecture Overview

The ReCall model implementation provides parallelized LLaMA models built on Megatron-LM infrastructure. The architecture consists of multiple model variants optimized for different use cases including packed input processing, pipeline parallelism, and value function estimation.

**Core Model Architecture with Concrete Classes**

```mermaid
graph TD
    subgraph "Model Registry System"
        MR["ModelRegistry"] --> LMC["load_model_cls()"]
        MODELS["_MODELS dict"] --> MR
    end
    
    subgraph "Base Model Classes"
        PLM["ParallelLlamaModel"] --> PLCL["ParallelLlamaForCausalLM"]
        PLM --> Embed["VocabParallelEmbedding"]
        PLM --> Layers["ParallelLlamaDecoderLayer[]"]
        PLM --> Norm["ParallelLlamaRMSNorm"]
    end
    
    subgraph "RmPad Variants (Packed Inputs)"
        PLMRP["ParallelLlamaModelRmPad"] --> PLCLRP["ParallelLlamaForCausalLMRmPad"]
        PLMRP --> PLVRP["ParallelLlamaForValueRmPad"]
        PLMRP --> LayersRP["ParallelLlamaDecoderLayerRmPad[]"]
    end
    
    subgraph "Pipeline Parallel Variants"
        PLMRPPP["ParallelLlamaModelRmPadPP"] --> PLCLRPPP["ParallelLlamaForCausalLMRmPadPP"]
        PLMRPPP --> PLVRPPP["ParallelLlamaForValueRmPadPP"]
    end
    
    LMC --> PLCLRPPP
    LMC --> PLVRPPP
    LMC --> PLCLRP
```

Sources: [src/verl/models/llama/megatron/modeling_llama_megatron.py:75-668](), [src/verl/models/registry.py:22-54]()

## Core Model Classes

### ParallelLlamaModel

The base transformer model implementation that serves as the foundation for causal language modeling.

**Key Components:**
- `embed_tokens`: `VocabParallelEmbedding` for token embeddings with tensor parallelism
- `layers`: List of `ParallelLlamaDecoderLayer` instances
- `norm`: `ParallelLlamaRMSNorm` for final layer normalization

```mermaid
graph TD
    subgraph "ParallelLlamaModel Structure"
        Input["input_ids: torch.LongTensor"] --> Embed["embed_tokens<br/>VocabParallelEmbedding"]
        Embed --> Layers["layers: nn.ModuleList<br/>ParallelLlamaDecoderLayer[]"]
        Layers --> Norm["norm<br/>ParallelLlamaRMSNorm"]
        Norm --> Output["hidden_states: torch.Tensor"]
    end
    
    subgraph "Forward Flow Details"
        Embed --> AM["_prepare_decoder_attention_mask()"]
        AM --> Loop["for decoder_layer in layers"]
        Loop --> Norm
    end
```

Sources: [src/verl/models/llama/megatron/modeling_llama_megatron.py:75-157]()

### ParallelLlamaForCausalLM

Extends `ParallelLlamaModel` with a language modeling head for text generation.

**Key Methods:**
- `forward()`: Processes input through model and applies `lm_head`
- `lm_head`: `ColumnParallelLinear` layer for vocabulary prediction

Sources: [src/verl/models/llama/megatron/modeling_llama_megatron.py:159-215]()

## Model Variants

### RmPad Models (Packed Input Processing)

RmPad variants optimize inference by removing padding tokens and using packed input format with Flash Attention.

**ParallelLlamaModelRmPad**

Specialized for handling variable-length sequences without padding:

**Key Features:**
- Processes packed inputs with `unpad_input()` and `pad_input()` from Flash Attention
- Uses `sequence_parallel` for distributed processing
- Supports `cu_seqlens` (cumulative sequence lengths) format

**Forward Signature:**
```python
forward(input_ids, position_ids, sequence_length, indices, cu_seqlens, max_seqlen_in_batch)
```

**ParallelLlamaForValueRmPad**

Extends RmPad functionality for value function estimation in RL training:

**Key Differences:**
- `lm_head`: Standard `nn.Linear` with output size 1 instead of vocab size
- Marks parameters for sequence parallelism with `mark_parameter_as_sequence_parallel()`
- Returns scalar values for each token position

Sources: [src/verl/models/llama/megatron/modeling_llama_megatron.py:220-399]()

### Pipeline Parallel Models

Pipeline parallel variants distribute model layers across multiple devices for very large models.

**ParallelLlamaModelRmPadPP**

**Key Components:**
- `pre_process` and `post_process` flags determine layer responsibilities
- `num_layer_per_pp`: Layers per pipeline stage
- `set_input_tensor()`: Handles inter-stage communication

**Layer Distribution Logic:**
```python
pp_rank = mpu.get_pipeline_model_parallel_rank()
vpp_rank = mpu.get_virtual_pipeline_model_parallel_rank()
offset = vpp_rank * (config.num_hidden_layers // vpp_size) + (pp_rank * num_layer_vpp_chunk)
```

Sources: [src/verl/models/llama/megatron/modeling_llama_megatron.py:406-668]()

## Model Registry System

The `ModelRegistry` provides dynamic loading of model classes based on architecture strings.

**Supported Model Mappings:**

| Architecture | Module | Classes |
|--------------|--------|---------|
| `LlamaForCausalLM` | `llama` | `ParallelLlamaForCausalLMRmPadPP`, `ParallelLlamaForValueRmPadPP`, `ParallelLlamaForCausalLMRmPad` |
| `Qwen2ForCausalLM` | `qwen2` | `ParallelQwen2ForCausalLMRmPadPP`, `ParallelQwen2ForValueRmPadPP`, `ParallelQwen2ForCausalLMRmPad` |
| `MistralForCausalLM` | `mistral` | `ParallelMistralForCausalLMRmPadPP`, `ParallelMistralForValueRmPadPP`, `ParallelMistralForCausalLMRmPad` |

**Usage Pattern:**
```python
model_cls = ModelRegistry.load_model_cls("LlamaForCausalLM", value=False)  # Returns actor/ref class
value_cls = ModelRegistry.load_model_cls("LlamaForCausalLM", value=True)   # Returns critic/rm class
```

Sources: [src/verl/models/registry.py:22-54]()

## Layer Implementation Details

The model implementations rely on specialized layer classes imported from the `layers` module.

**Core Layer Components:**

```mermaid
graph TD
    subgraph "Layer Architecture"
        Input["Input Tensors"] --> DL["ParallelLlamaDecoderLayer"]
        DL --> DLRP["ParallelLlamaDecoderLayerRmPad"]
        
        subgraph "Layer Components (Referenced)"
            Norm["ParallelLlamaRMSNorm"]
            Attn["ParallelLlamaAttention"] 
            MLP["ParallelLlamaMLP"]
        end
        
        DL --> Norm
        DL --> Attn
        DL --> MLP
    end
    
    subgraph "Tensor Parallel Operations"
        VPE["VocabParallelEmbedding"] --> CPL["ColumnParallelLinear"]
        CPL --> GATHER["gather_from_tensor_model_parallel_region()"]
    end
```

**Key Tensor Parallel Operations:**
- `VocabParallelEmbedding`: Distributed token embeddings
- `ColumnParallelLinear`: Column-wise distributed linear layers
- `gather_from_tensor_model_parallel_region()`: Collects distributed outputs

Sources: [src/verl/models/llama/megatron/modeling_llama_megatron.py:38](), [src/verl/models/llama/megatron/modeling_llama_megatron.py:92-94](), [src/verl/models/llama/megatron/modeling_llama_megatron.py:205]()

## Component Interfaces

### Model Configuration Integration

All model classes integrate with Megatron's configuration system through the `TransformerConfig`:

```python
self.config: TransformerConfig = convert_config(config, megatron_config)
```

**Configuration Flow:**
- `LlamaConfig` (Hugging Face) → `convert_config()` → `TransformerConfig` (Megatron)
- `ModelParallelConfig` provides parallelization settings

### Tensor Parallel Parameter Management

Models use utility functions for configuring parallel operations:

**Embedding Layer Setup:**
```python
embedding_kwargs = tp_utils.get_default_kwargs_for_parallel_embedding()
tp_utils.update_kwargs_with_config(embedding_kwargs, self.megatron_config)
```

**Linear Layer Setup:**
```python
column_kwargs = tp_utils.get_default_kwargs_for_column_parallel_linear()
tp_utils.update_kwargs_with_config(column_kwargs, self.megatron_config)
```

### Sequence Parallel Integration

RmPad models integrate sequence parallelism for efficient processing:

**Input Processing:**
```python
if self.megatron_config.sequence_parallel:
    inputs_embeds = tensor_parallel.scatter_to_sequence_parallel_region(inputs_embeds)
```

**Output Gathering:**
```python
if self.megatron_config.sequence_parallel:
    logits = tensor_parallel.gather_from_sequence_parallel_region(logits)
```

Sources: [src/verl/models/llama/megatron/modeling_llama_megatron.py:85-94](), [src/verl/models/llama/megatron/modeling_llama_megatron.py:266-267](), [src/verl/models/llama/megatron/modeling_llama_megatron.py:386-388]()

## Input/Output Specifications

### Standard Model Interface

**Input Format:**
- `input_ids`: `torch.LongTensor` of shape `(batch_size, sequence_length)`
- `attention_mask`: `torch.Tensor` of shape `(batch_size, sequence_length)` (optional)
- `position_ids`: `torch.LongTensor` of shape `(batch_size, sequence_length)` (optional)

**Output Format:**
- `CausalLMOutputWithPast` with `logits` of shape `(batch_size, sequence_length, vocab_size)`

### RmPad Model Interface

**Input Format (Packed):**
- `input_ids`: `torch.Tensor` of shape `(1, total_nnz)` where `total_nnz` is sum of all sequence lengths
- `indices`: Token position indices from `unpad_input()`
- `cu_seqlens`: Cumulative sequence lengths
- `max_seqlen_in_batch`: Maximum sequence length in batch

**Processing Flow:**
```python
input_ids, indices, cu_seqlens, max_seqlen_in_batch = unpad_input(input_ids, attention_mask)
# Process through model...
logits = pad_input(logits, indices, batch_size, seqlen=sequence_length)
```

### Pipeline Parallel Interface

**Additional Methods:**
- `set_input_tensor(input_tensor)`: Receives activations from previous pipeline stage
- Input tensor handling varies by `pre_process` and `post_process` flags

Sources: [src/verl/models/llama/megatron/modeling_llama_megatron.py:121-135](), [src/verl/models/llama/megatron/modeling_llama_megatron.py:246-262](), [src/verl/models/llama/megatron/modeling_llama_megatron.py:331-347](), [src/verl/models/llama/megatron/modeling_llama_megatron.py:542-551]()

## Key Implementation Files

| Component | File Path | Key Classes |
|-----------|-----------|-------------|
| Main Model Implementation | `src/verl/models/llama/megatron/modeling_llama_megatron.py` | `ParallelLlamaModel`, `ParallelLlamaForCausalLM`, `ParallelLlamaModelRmPad`, `ParallelLlamaForCausalLMRmPad`, `ParallelLlamaModelRmPadPP` |
| Model Registry | `src/verl/models/registry.py` | `ModelRegistry`, `_MODELS` |
| Layer Implementations | `src/verl/models/llama/megatron/layers.py` | `ParallelLlamaDecoderLayer`, `ParallelLlamaRMSNorm` (referenced) |

Sources: [src/verl/models/llama/megatron/modeling_llama_megatron.py](), [src/verl/models/registry.py]()

## Summary

The Model Infrastructure in ReCall provides a robust framework for adapting and parallelizing large language models, with a particular focus on Llama models. The VERL model framework enables efficient parallel processing through a structured adaptation process and support for multiple types of parallelism (Tensor, Data, and Pipeline). This infrastructure forms the foundation for model training, inference, and evaluation capabilities in the repository.

For details on how these models are evaluated, see [Evaluation System](#2), and for information on the available datasets, see [Data Management](#4).

---

