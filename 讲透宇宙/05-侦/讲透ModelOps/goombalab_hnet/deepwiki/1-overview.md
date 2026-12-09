<!-- source: DeepWiki mcp.deepwiki.com · repo goombalab/hnet · page 1 Overview · fetched 2026-11-28 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [hnet/__init__.py](hnet/__init__.py)

</details>



This document provides a comprehensive overview of the H-Net repository, covering its purpose, architecture, and key components. It serves as an entry point for understanding the hierarchical sequence modeling system and its implementation.

For detailed configuration information, see **4. Configuration System**. For usage instructions, see **6. Usage Guide**. For architecture deep-dive, see **3. Architecture**.

## What is H-Net?

H-Net is a hierarchical sequence modeling architecture that implements **Dynamic Chunking** for end-to-end hierarchical sequence processing [README.md:14-16](). It operates as a `(B, L, D) -> (B, L, D)` sequence model, where sequences are dynamically segmented into chunks and processed hierarchically before being re-aggregated [README.md:28]().

The system's key innovation is its ability to adaptively determine sequence boundaries and process different segments with appropriate computational mechanisms, combining the efficiency of State Space Models (SSMs) with the expressiveness of Multi-Head Attention [README.md:18-32]().

**Sources:** [README.md:1-89]()

## Repository Structure

The H-Net codebase is organized into a clean modular structure:

```mermaid
graph TB
    subgraph "hnet Repository"
        subgraph "configs/"
            CONFIG_1L["hnet_1stage_L.json"]
            CONFIG_1XL["hnet_1stage_XL.json"]
            CONFIG_2L["hnet_2stage_L.json"]
            CONFIG_2XL["hnet_2stage_XL.json"]
            CONFIG_CN["hnet_2stage_XL_chinese.json"]
            CONFIG_CODE["hnet_2stage_XL_code.json"]
        end
        
        subgraph "hnet/models/"
            CONFIG_PY["config_hnet.py"]
            HNET_PY["hnet.py"]
            MIXER_PY["mixer_seq.py"]
        end
        
        subgraph "hnet/modules/"
            DC_PY["dc.py"]
            ISO_PY["isotropic.py"]
            MHA_PY["mha.py"]
            MLP_PY["mlp.py"]
            BLOCK_PY["block.py"]
            ROTARY_PY["rotary.py"]
            UTILS_PY["utils.py"]
        end
        
        GENERATE["generate.py"]
    end
    
    CONFIG_PY --> CONFIG_1L
    CONFIG_PY --> CONFIG_1XL
    CONFIG_PY --> CONFIG_2L
    CONFIG_PY --> CONFIG_2XL
    CONFIG_PY --> CONFIG_CN
    CONFIG_PY --> CONFIG_CODE
    
    HNET_PY --> DC_PY
    HNET_PY --> ISO_PY
    MIXER_PY --> HNET_PY
    GENERATE --> MIXER_PY
    
    DC_PY --> BLOCK_PY
    ISO_PY --> BLOCK_PY
    BLOCK_PY --> MHA_PY
    BLOCK_PY --> MLP_PY
    MHA_PY --> ROTARY_PY
```

| Directory | Purpose | Key Files |
|-----------|---------|-----------|
| `configs/` | Model configuration files | JSON files defining model variants [README.md:24]() |
| `hnet/models/` | Core H-Net implementation | `hnet.py`, `mixer_seq.py`, `config_hnet.py` [README.md:26-29]() |
| `hnet/modules/` | Modular components | `dc.py`, `isotropic.py`, attention/MLP modules [README.md:30-32]() |
| Root | User interface | `generate.py` for text generation [README.md:33]() |

**Sources:** [README.md:21-34]()

## Architecture Overview

H-Net implements a hierarchical processing pipeline with dynamic chunking as its core mechanism:

```mermaid
graph LR
    subgraph "Input Processing"
        INPUT["Input Sequence<br/>(B, L, D)"]
        EMBED["Token Embeddings<br/>ByteTokenizer"]
    end
    
    subgraph "H-Net Core Architecture"
        subgraph "Dynamic Chunking System"
            ROUTING["RoutingModule<br/>(dc.py)"]
            CHUNK["ChunkLayer<br/>(dc.py)"]
            DECHUNK["DeChunkLayer<br/>(dc.py)"]
        end
        
        subgraph "Processing Pathways"
            SSM["Mamba2Wrapper<br/>(block.py)"]
            ATTN["CausalMHA<br/>(mha.py)"]
            ISO["Isotropic<br/>(isotropic.py)"]
        end
    end
    
    subgraph "Output Generation"
        LM_HEAD["HNetForCausalLM<br/>(mixer_seq.py)"]
        OUTPUT["Output Logits<br/>Next Token Prediction"]
    end
    
    INPUT --> EMBED
    EMBED --> ROUTING
    ROUTING --> CHUNK
    CHUNK --> SSM
    CHUNK --> ATTN
    CHUNK --> ISO
    SSM --> DECHUNK
    ATTN --> DECHUNK
    ISO --> DECHUNK
    DECHUNK --> LM_HEAD
    LM_HEAD --> OUTPUT
```

The architecture processes sequences through three main stages:

1. **Dynamic Chunking**: The `RoutingModule` determines sequence boundaries, while `ChunkLayer` segments the input [README.md:31]().
2. **Hierarchical Processing**: Different chunks are processed by appropriate mechanisms such as `Mamba2Wrapper`, `CausalMHA`, or `Isotropic` layers [README.md:28-32]().
3. **Re-aggregation**: `DeChunkLayer` reconstructs the full sequence for output [README.md:31]().

**Sources:** [README.md:21-34](), [hnet/__init__.py:1-4]()

## Model Variants

H-Net offers multiple model configurations optimized for different use cases and datasets:

| Model | Architecture | Parameters | Training Data | Compute Match |
|-------|-------------|------------|---------------|---------------|
| `hnet_1stage_L` | 1-stage | Large | FineWeb-Edu 100B | GPT-3 Large |
| `hnet_1stage_XL` | 1-stage | XL | FineWeb-Edu 100B | GPT-3 XL |
| `hnet_2stage_L` | 2-stage | Large | FineWeb-Edu 100B | GPT-3 Large |
| `hnet_2stage_XL` | 2-stage | XL | FineWeb-Edu 100B | GPT-3 XL |
| `hnet_2stage_XL_chinese` | 2-stage | XL | FineWeb-Edu Chinese V2.1 46B | GPT-3 XL |
| `hnet_2stage_XL_code` | 2-stage | XL | Pile Github 46B | GPT-3 XL |

```mermaid
graph TB
    subgraph "Model Variants"
        subgraph "Architecture Types"
            STAGE1["1-Stage Architecture<br/>hnet_1stage_*"]
            STAGE2["2-Stage Architecture<br/>hnet_2stage_*"]
        end
        
        subgraph "Size Categories"
            LARGE["Large Models<br/>*_L"]
            XL["XL Models<br/>*_XL"]
        end
        
        subgraph "Domain Specializations"
            GENERAL["General Purpose<br/>English Text"]
            CHINESE["Chinese Language<br/>hnet_2stage_XL_chinese"]
            CODE["Code Generation<br/>hnet_2stage_XL_code"]
        end
    end
    
    subgraph "Training Data"
        FINEWEB["FineWeb-Edu<br/>100B tokens"]
        FINEWEB_CN["FineWeb-Edu Chinese V2.1<br/>46B tokens"]
        PILE_GH["Pile Github<br/>46B tokens"]
    end
    
    GENERAL --> FINEWEB
    CHINESE --> FINEWEB_CN
    CODE --> PILE_GH
```

All pretrained models are available on [Hugging Face](https://huggingface.co/cartesia-ai) [README.md:58-60]().

**Sources:** [README.md:56-65]()

## Core Components

The H-Net system is built from modular components that work together to implement hierarchical sequence processing:

```mermaid
graph TB
    subgraph "High-Level Models"
        CAUSAL_LM["HNetForCausalLM<br/>(mixer_seq.py)"]
        HNET_CORE["HNet<br/>(hnet.py)"]
        CONFIG["HNetConfig<br/>(config_hnet.py)"]
    end
    
    subgraph "Dynamic Chunking Components"
        ROUTING["RoutingModule<br/>(dc.py)"]
        CHUNK_LAYER["ChunkLayer<br/>(dc.py)"]
        DECHUNK_LAYER["DeChunkLayer<br/>(dc.py)"]
    end
    
    subgraph "Processing Modules"
        ISOTROPIC["Isotropic<br/>(isotropic.py)"]
        CAUSAL_MHA["CausalMHA<br/>(mha.py)"]
        SWIGLU["SwiGLU<br/>(mlp.py)"]
        BLOCK["Block / create_block<br/>(block.py)"]
    end
    
    subgraph "Utilities"
        ROTARY["RotaryEmbedding<br/>(rotary.py)"]
        UTILS["Utility Functions<br/>(utils.py)"]
    end
    
    CAUSAL_LM --> HNET_CORE
    CAUSAL_LM --> CONFIG
    HNET_CORE --> ROUTING
    HNET_CORE --> CHUNK_LAYER
    HNET_CORE --> DECHUNK_LAYER
    HNET_CORE --> ISOTROPIC
    
    ISOTROPIC --> BLOCK
    BLOCK --> CAUSAL_MHA
    BLOCK --> SWIGLU
    CAUSAL_MHA --> ROTARY
```

### Key Component Roles

| Component | File | Purpose |
|-----------|------|---------|
| `HNetForCausalLM` | `hnet/models/mixer_seq.py` | Language model wrapper with generation capabilities [hnet/__init__.py:1]() |
| `HNet` | `hnet/models/hnet.py` | Core sequence model implementing hierarchical processing [README.md:28]() |
| `RoutingModule` | `hnet/modules/dc.py` | Determines chunking boundaries dynamically [README.md:31]() |
| `ChunkLayer`/`DeChunkLayer` | `hnet/modules/dc.py` | Segment and reconstruct sequences [README.md:31]() |
| `Isotropic` | `hnet/modules/isotropic.py` | Non-hierarchical processing components [README.md:32]() |
| `CausalMHA` | `hnet/modules/mha.py` | Multi-head attention with causal masking |

**Sources:** [README.md:21-32](), [hnet/__init__.py:1-4]()

## Usage

H-Net is designed for text generation and can be used through the provided `generate.py` script [README.md:33]():

```bash
python generate.py --model-path hnet_2stage_XL.pt --config-path configs/hnet_2stage_XL.json --max-tokens 1024 --temperature 1.0 --top-p 1.0
```

The system supports interactive text generation with configurable parameters for temperature, top-p sampling, and maximum token length [README.md:70-76]().

**Sources:** [README.md:68-78]()

---

