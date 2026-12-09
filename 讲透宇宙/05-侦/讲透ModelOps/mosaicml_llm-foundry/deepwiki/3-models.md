<!-- source: DeepWiki mcp.deepwiki.com · repo mosaicml/llm-foundry · page 3 Models · fetched 2026-11-28 -->

# Models

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [llmfoundry/command_utils/data_prep/convert_delta_to_contrastive_mds.py](llmfoundry/command_utils/data_prep/convert_delta_to_contrastive_mds.py)
- [llmfoundry/data/contrastive_pairs/__init__.py](llmfoundry/data/contrastive_pairs/__init__.py)
- [llmfoundry/models/__init__.py](llmfoundry/models/__init__.py)
- [llmfoundry/models/hf/hf_base.py](llmfoundry/models/hf/hf_base.py)
- [llmfoundry/models/hf/hf_causal_lm.py](llmfoundry/models/hf/hf_causal_lm.py)
- [llmfoundry/models/hf/hf_fsdp.py](llmfoundry/models/hf/hf_fsdp.py)
- [llmfoundry/models/layers/attention.py](llmfoundry/models/layers/attention.py)
- [llmfoundry/models/layers/blocks.py](llmfoundry/models/layers/blocks.py)
- [llmfoundry/models/llm_embed/README.md](llmfoundry/models/llm_embed/README.md)
- [llmfoundry/models/llm_embed/__init__.py](llmfoundry/models/llm_embed/__init__.py)
- [llmfoundry/models/mpt/configuration_mpt.py](llmfoundry/models/mpt/configuration_mpt.py)
- [llmfoundry/models/mpt/modeling_mpt.py](llmfoundry/models/mpt/modeling_mpt.py)
- [setup.py](setup.py)
- [tests/models/hf/test_hf_base.py](tests/models/hf/test_hf_base.py)
- [tests/models/hf/test_hf_config.py](tests/models/hf/test_hf_config.py)
- [tests/models/test_model.py](tests/models/test_model.py)

</details>



This page provides an overview of the model architectures and implementations available in LLM Foundry. It focuses on the core MPT (Mosaic Pretrained Transformer) architecture and HuggingFace model integrations, detailing their structures, configurations, and capabilities.

## Model Architecture Overview

LLM Foundry primarily supports two types of model architectures:

1.  **MPT (Mosaic Pretrained Transformer)** - A transformer-based architecture developed by MosaicML with optimizations like ALiBi, Flash Attention, and MoE support [llmfoundry/models/mpt/modeling_mpt.py:3-6]().
2.  **HuggingFace Models** - Integration with popular model architectures from the HuggingFace transformers library, wrapped for use with Composer [llmfoundry/models/hf/hf_causal_lm.py:3-25]().

### Natural Language to Code Entity Mapping

The following diagram maps high-level model concepts to their specific implementations in the codebase.

```mermaid
graph TD
    subgraph "Natural Language Concepts"
        Concept_MPT["MPT Model Family"]
        Concept_HF["HF Integration"]
        Concept_PEFT["Parameter Efficiency"]
    end

    subgraph "Code Entity Space (llmfoundry/models/)"
        MPT_Core["MPTForCausalLM"]
        MPT_Cfg["MPTConfig"]
        HF_Causal["ComposerHFCausalLM"]
        HF_Base["BaseHuggingFaceModel"]
        HF_FSDP["prepare_hf_model_for_fsdp"]
    end

    Concept_MPT -- "Defined in" --> MPT_Core
    Concept_MPT -- "Configured by" --> MPT_Cfg
    Concept_HF -- "Implements" --> HF_Causal
    HF_Causal -- "Inherits" --> HF_Base
    Concept_PEFT -- "Managed via" --> HF_Base
    HF_Base -- "Distributed via" --> HF_FSDP
```

Sources:
- [llmfoundry/models/mpt/modeling_mpt.py:373-508]()
- [llmfoundry/models/mpt/configuration_mpt.py:25-57]()
- [llmfoundry/models/hf/hf_causal_lm.py:30-110]()
- [llmfoundry/models/hf/hf_base.py:54-154]()
- [llmfoundry/models/hf/hf_fsdp.py:131-145]()

## MPT Architecture

The MPT (Mosaic Pretrained Transformer) architecture is a GPT-style model optimized for training stability and efficiency. It is the backbone for models like MPT-7B and DBRX [README.md:43-73]().

### MPT Model Structure

```mermaid
flowchart TD
    subgraph "MPTForCausalLM [modeling_mpt.py]"
        MPTModel["MPTModel (Backbone)"]
        LMHead["lm_head (Linear)"]
    end
    
    subgraph "MPTModel"
        TokenEmb["wte (SharedEmbedding)"]
        Blocks["blocks (nn.ModuleList of MPTBlock)"]
        Norm["norm_f (LayerNorm)"]
    end
    
    subgraph "MPTBlock [blocks.py]"
        direction TB
        B_Norm1["norm_1"]
        B_Attn["attn (Attention)"]
        B_Norm2["norm_2"]
        B_FFN["ffn (FFN)"]
    end
    
    MPTModel --> TokenEmb
    MPTModel --> Blocks
    Blocks --> MPTBlock
    MPTBlock --> B_Norm1 --> B_Attn --> B_Norm2 --> B_FFN
    MPTModel --> Norm
    MPTForCausalLM --> MPTModel
    MPTForCausalLM --> LMHead
```

Sources:
- [llmfoundry/models/mpt/modeling_mpt.py:373-466]()
- [llmfoundry/models/layers/blocks.py:33-144]()

### MPT Configuration
The `MPTConfig` class handles hyperparameters including model dimensions, attention implementation, and MoE settings [llmfoundry/models/mpt/configuration_mpt.py:25-112]().

For details, see [MPT Architecture](#3.1).

## HuggingFace Model Integration

LLM Foundry provides a wrapper system to bring HuggingFace models into the Composer ecosystem, enabling features like FSDP sharding and optimized dataloading for standard architectures (LLaMA, Mistral, etc.) [llmfoundry/models/hf/hf_base.py:54-75]().

### Integration Components

| Class/Function | Role |
| :--- | :--- |
| `ComposerHFCausalLM` | Standard wrapper for HF Causal Language Models [llmfoundry/models/hf/hf_causal_lm.py:30-62](). |
| `BaseHuggingFaceModel` | Base class handling metrics, PEFT, and model transformation [llmfoundry/models/hf/hf_base.py:54-97](). |
| `prepare_hf_model_for_fsdp` | Utility to wrap HF layers for Fully Sharded Data Parallel [llmfoundry/models/hf/hf_fsdp.py:131-145](). |

For details, see [HuggingFace Model Integration](#3.2).

## Model Layers and Components

Models are built using a registry-based system for modular components. This allows users to swap attention implementations or FFN types via configuration [llmfoundry/models/layers/blocks.py:12-20]().

### Component Building Blocks

```mermaid
graph LR
    subgraph "Layer Registry [layers_registry.py]"
        AttnReg["attention_classes"]
        NormReg["norms"]
        FFNReg["ffns_with_megablocks"]
    end

    subgraph "Implementations"
        MHA["MultiheadAttention"]
        MQA["MultiQueryAttention"]
        GQA["GroupedQueryAttention"]
        MPTMLP["MPTMLP / MPTGLU"]
        LPLN["LPLayerNorm"]
    end

    AttnReg --> MHA & MQA & GQA
    NormReg --> LPLN
    FFNReg --> MPTMLP
```

- **Attention**: Supports Multi-Head, Multi-Query, and Grouped-Query Attention with Flash Attention v2 integration [llmfoundry/models/layers/attention.py:26-33]().
- **FFN**: Includes support for standard MLPs, Gated Linear Units (GLU), and MegaBlocks-based Mixture of Experts (MoE) [llmfoundry/models/layers/blocks.py:132-139]().
- **Normalization**: Features "Low Precision LayerNorm" for improved training stability [llmfoundry/models/mpt/modeling_mpt.py:78]().

For details, see [Model Layers and Components](#3.3).

Sources:
- [llmfoundry/models/layers/attention.py:26-33]()
- [llmfoundry/models/layers/blocks.py:132-139]()
- [llmfoundry/models/mpt/configuration_mpt.py:102-103]()
- [llmfoundry/models/mpt/modeling_mpt.py:29-30]()

---

