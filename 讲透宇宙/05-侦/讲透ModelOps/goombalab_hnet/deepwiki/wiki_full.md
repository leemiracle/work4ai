# Page: Overview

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

# Page: Getting Started

# Getting Started

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [generate.py](generate.py)
- [pyproject.toml](pyproject.toml)

</details>



This document provides step-by-step instructions for installing, configuring, and running H-Net models for text generation. It covers the essential setup process and demonstrates basic usage patterns to get you productive quickly.

For detailed information about H-Net's architecture and design principles, see [Architecture](). For comprehensive usage examples and advanced features, see [Usage Guide]().

## Prerequisites

H-Net requires Python 3.9 or higher and specific dependencies for optimal performance. The system is designed to work with CUDA-enabled GPUs for efficient inference, though CPU execution is supported.

### System Requirements

| Component | Requirement |
|-----------|-------------|
| Python | >= 3.9 |
| PyTorch | >= 2.5.1 |
| CUDA | Recommended for GPU acceleration |

**Sources:** [pyproject.toml:12-14](), [README.md:38-39]()

## Installation

### Basic Installation

Clone the repository and install the package in development mode:

```bash
git clone https://github.com/goombalab/hnet
cd hnet
pip install -e .
```

This installs H-Net with all required dependencies specified in the project configuration.

**Sources:** [README.md:41-46]()

### Mamba SSM Installation

For optimal performance, the project strongly recommends building the `mamba_ssm` package from the latest source:

```bash
git clone https://github.com/state-spaces/mamba
cd mamba
pip install .
```

The Mamba State Space Model package is critical for H-Net's hierarchical sequence modeling capabilities.

**Sources:** [README.md:49-54]()

### Dependency Overview

The installation process automatically handles these core dependencies:

```mermaid
graph TD
    "hnet_Package"["hnet Package"]
    "torch"["torch>=2.5.1"]
    "triton"["triton>=3.2.0"]
    "mamba_ssm"["mamba_ssm (git)"]
    "flash_attn"["flash_attn==2.8.0.post2"]
    "causal_conv1d"["causal_conv1d (git)"]
    "einops"["einops"]
    "optree"["optree"]
    "regex"["regex"]
    "omegaconf"["omegaconf"]
    
    "hnet_Package" --> "torch"
    "hnet_Package" --> "triton"
    "hnet_Package" --> "mamba_ssm"
    "hnet_Package" --> "flash_attn"
    "hnet_Package" --> "causal_conv1d"
    "hnet_Package" --> "einops"
    "hnet_Package" --> "optree"
    "hnet_Package" --> "regex"
    "hnet_Package" --> "omegaconf"
```

**Sources:** [pyproject.toml:13-23]()

## Model Access

H-Net provides several pretrained models through Hugging Face Hub under the `cartesia-ai` organization.

### Available Models

| Model | Size | Architecture | Training Data | Compute Match |
|-------|------|--------------|---------------|---------------|
| `hnet_1stage_L` | Large | 1-stage | FineWeb-Edu (100B tokens) | GPT-3 Large |
| `hnet_1stage_XL` | Extra Large | 1-stage | FineWeb-Edu (100B tokens) | GPT-3 XL |
| `hnet_2stage_L` | Large | 2-stage | FineWeb-Edu (100B tokens) | GPT-3 Large |
| `hnet_2stage_XL` | Extra Large | 2-stage | FineWeb-Edu (100B tokens) | GPT-3 XL |
| `hnet_2stage_XL_chinese` | Extra Large | 2-stage | FineWeb-Edu Chinese V2.1 | GPT-3 XL |
| `hnet_2stage_XL_code` | Extra Large | 2-stage | Pile Github | GPT-3 XL |

**Sources:** [README.md:58-63]()

## Basic Usage

### Text Generation Workflow

The primary interface for using H-Net is the `generate.py` script, which provides an interactive text generation environment.

```mermaid
graph LR
    "User_Input"["User Prompt"]
    "generate_py"["generate.py script"]
    "ByteTokenizer"["ByteTokenizer"]
    "HNetForCausalLM"["HNetForCausalLM"]
    "Output_Text"["Generated Text"]
    
    "User_Input" --> "generate_py"
    "generate_py" --> "ByteTokenizer"
    "ByteTokenizer" --> "HNetForCausalLM"
    "HNetForCausalLM" --> "Output_Text"
    "Output_Text" --> "User_Input"
```

**Sources:** [generate.py:8-14](), [generate.py:165-206](), [README.md:68-76]()

### Command Line Interface

The basic syntax for text generation requires both the model checkpoint and the configuration file:

```bash
python generate.py --model-path [MODEL_CKPT] --config-path [CONFIG]
```

#### Parameters

| Parameter | Description | Default |
|-----------|-------------|---------|
| `--model-path` | Path to model checkpoint (.pt file) | Required |
| `--config-path` | Path to model configuration (.json file) | Required |
| `--max-tokens` | Maximum tokens to generate | 1024 |
| `--temperature` | Sampling temperature (higher = more random) | 1.0 |
| `--top-p` | Top-p sampling parameter | 1.0 |

**Sources:** [generate.py:125-154]()

### Example Usage

Generate text with a 2-stage XL model:

```bash
python generate.py \
    --model-path hnet_2stage_XL.pt \
    --config-path configs/hnet_2stage_XL.json \
    --max-tokens 1024 \
    --temperature 1.0 \
    --top-p 1.0
```

**Sources:** [README.md:75-76]()

## Core Components for Getting Started

### Model Loading Process

The `load_from_pretrained` function initializes the model by parsing JSON configs into dataclasses before loading the state dictionary.

```mermaid
graph TD
    "JSON_Config"["configs/*.json"]
    "AttnConfig"["AttnConfig"]
    "SSMConfig"["SSMConfig"]
    "HNetConfig"["HNetConfig"]
    "HNetForCausalLM"["HNetForCausalLM"]
    "PT_Checkpoint"["*.pt file"]
    
    "JSON_Config" -- "pop attn_cfg" --> "AttnConfig"
    "JSON_Config" -- "pop ssm_cfg" --> "SSMConfig"
    "AttnConfig" --> "HNetConfig"
    "SSMConfig" --> "HNetConfig"
    "HNetConfig" --> "HNetForCausalLM"
    "PT_Checkpoint" -- "load_state_dict" --> "HNetForCausalLM"
```

**Sources:** [generate.py:17-50]()

### Tokenization System

H-Net uses a `ByteTokenizer` that operates at the byte level. During generation, the script maintains a buffer to handle multi-byte UTF-8 sequences.

```mermaid
graph LR
    "Prompt"["Input String"]
    "ByteTokenizer_encode"["ByteTokenizer.encode()"]
    "Input_IDs"["input_ids (LongTensor)"]
    "model_step"["model.step()"]
    "Next_Token"["next_token (LongTensor)"]
    "ByteTokenizer_decode"["ByteTokenizer.decode()"]
    "Decoded_Char"["Decoded String"]
    
    "Prompt" --> "ByteTokenizer_encode"
    "ByteTokenizer_encode" --> "Input_IDs"
    "Input_IDs" --> "model_step"
    "model_step" --> "Next_Token"
    "Next_Token" --> "ByteTokenizer_decode"
    "ByteTokenizer_decode" --> "Decoded_Char"
```

The tokenizer utilizes specific indices:
- **BOS Index**: Used to initialize sequences via `add_bos=True` in `encode`.
- **EOS Index**: Used to break the generation loop when the model predicts the end of sequence.

**Sources:** [generate.py:73-79](), [generate.py:110-111](), [generate.py:165-202]()

## Interactive Generation

When running `generate.py`, the system enters an infinite loop:
1. **Prompt Input**: User provides a text string.
2. **Prefill**: The model processes the prompt using `model.forward` with an `inference_cache`.
3. **Incremental Step**: The model generates new tokens one-by-one using `model.step`.
4. **UTF-8 Buffering**: The script attempts to decode the byte buffer iteratively (up to 4 bytes) to ensure valid UTF-8 characters are printed as they become complete.

**Sources:** [generate.py:81-87](), [generate.py:117-118](), [generate.py:167-202]()

## Next Steps

After completing the basic setup:

1. **Explore Model Variants**: Check the `configs/` directory for different `arch_layout` structures.
2. **Understand Architecture**: Learn about the `HNet` class in `hnet/models/hnet.py`.
3. **Advanced Usage**: See how `inference_params` are used for KV caching and state management.

**Sources:** [README.md:24-34]()

---

# Page: Architecture

# Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [hnet/models/hnet.py](hnet/models/hnet.py)
- [hnet/models/mixer_seq.py](hnet/models/mixer_seq.py)
- [hnet/modules/dc.py](hnet/modules/dc.py)

</details>



This document provides a comprehensive overview of H-Net's hierarchical architecture, covering the core design principles, system components, and data flow patterns that enable dynamic chunking for end-to-end sequence modeling. For detailed information about the main `HNet` class implementation, see [Core Model (HNet)](#3.1). For the language modeling interface, see [Language Model Interface](#3.2). For an in-depth explanation of the dynamic chunking mechanism, see [Dynamic Chunking](#3.3).

## Overview

H-Net implements a hierarchical sequence modeling architecture that dynamically segments input sequences into variable-length chunks based on learned boundary predictions. The system operates through multiple stages, where each stage can contain hierarchical processing or isotropic (non-hierarchical) components. The architecture is designed to handle sequences of arbitrary length while maintaining computational efficiency through its dynamic chunking mechanism.

## Core Design Principles

### Hierarchical Multi-Stage Processing

H-Net's architecture is built around a multi-stage hierarchical design where each stage can operate at different levels of abstraction. The system supports both 1-stage and 2-stage configurations, defined by the `arch_layout` in `HNetConfig` [hnet/models/hnet.py:56-68]().

```mermaid
graph TB
    subgraph "1-Stage Architecture"
        Input1["Input Sequence"] --> Stage1["Stage 0 (Innermost)"]
        Stage1 --> Output1["Output Sequence"]
    end
    
    subgraph "2-Stage Architecture"
        Input2["Input Sequence"] --> Stage2_0["Stage 0 (Outer)"]
        Stage2_0 --> Stage2_1["Stage 1 (Inner)"]
        Stage2_1 --> Stage2_0b["Stage 0 (Continued)"]
        Stage2_0b --> Output2["Output Sequence"]
    end
    
    Stage1 --> Iso1["Isotropic Processing"]
    Stage2_0 --> Hier1["Hierarchical Processing"]
    Stage2_1 --> Iso2["Isotropic Processing"]
```

Sources: [hnet/models/hnet.py:42-115](), [hnet/models/config_hnet.py]()

### Dynamic Chunking Mechanism

The core innovation of H-Net is its dynamic chunking system that adaptively segments sequences based on content rather than fixed boundaries. This mechanism consists of three key components:

```mermaid
graph LR
    HS["hidden_states"] --> RM["hnet.modules.dc.RoutingModule"]
    RM --> BP["boundary_predictions"]
    BP --> CL["hnet.modules.dc.ChunkLayer"]
    HS --> CL
    CL --> CS["chunked_sequences"]
    CS --> MN["main_network (HNet or Isotropic)"]
    MN --> PS["processed_sequences"]
    PS --> DCL["hnet.modules.dc.DeChunkLayer"]
    BP --> DCL
    DCL --> OS["output_sequences"]
```

Sources: [hnet/models/hnet.py:215-241](), [hnet/modules/dc.py:47-210]()

## System Components

### HNet Class Hierarchy

The `HNet` class serves as the central orchestrator of the hierarchical architecture. It determines whether to operate in innermost mode (isotropic processing) or hierarchical mode based on the `arch_layout` specification [hnet/models/hnet.py:56-68]().

```mermaid
graph TD
    HNet["hnet.models.hnet.HNet"] --> IsInnermost{"is_innermost?"}
    IsInnermost -->|Yes| MainNetwork["main_network: hnet.modules.isotropic.Isotropic"]
    IsInnermost -->|No| Encoder["encoder: hnet.modules.isotropic.Isotropic"]
    IsInnermost -->|No| MainNetworkH["main_network: hnet.models.hnet.HNet"]
    IsInnermost -->|No| Decoder["decoder: hnet.modules.isotropic.Isotropic"]
    IsInnermost -->|No| RoutingModule["routing_module: hnet.modules.dc.RoutingModule"]
    IsInnermost -->|No| ChunkLayer["chunk_layer: hnet.modules.dc.ChunkLayer"]
    IsInnermost -->|No| DeChunkLayer["dechunk_layer: hnet.modules.dc.DeChunkLayer"]
    IsInnermost -->|No| ResidualProj["residual_proj: nn.Linear"]
```

Sources: [hnet/models/hnet.py:42-115]()

### State Management

H-Net maintains complex state information through the `HNetState` dataclass, which tracks the state of all components across the hierarchical structure for efficient inference [hnet/models/hnet.py:33-40]().

| Component | State Type | Purpose |
|-----------|------------|---------|
| `encoder_state` | `IsotropicInferenceParams` | Tracks encoder layer states [hnet/models/hnet.py:35]() |
| `routing_module_state` | `RoutingModuleState` | Manages boundary prediction state [hnet/models/hnet.py:36]() |
| `main_network_state` | `HNetState` or `IsotropicInferenceParams` | Recursive state for nested processing [hnet/models/hnet.py:37]() |
| `dechunk_state` | `DeChunkState` | Handles sequence reconstruction state [hnet/models/hnet.py:38]() |
| `decoder_state` | `IsotropicInferenceParams` | Tracks decoder layer states [hnet/models/hnet.py:39]() |

Sources: [hnet/models/hnet.py:33-40](), [hnet/modules/dc.py:21-45]()

## Data Flow Architecture

### Forward Pass Processing

The forward pass through `HNet` follows a structured pipeline that varies based on whether the current stage is innermost or hierarchical [hnet/models/hnet.py:215-258]().

```mermaid
graph TD
    Input["Input: hidden_states (B, L, D)"] --> PadCheck{"pad_dimension?"}
    PadCheck -->|Yes| Pad["Concatenate padding"]
    PadCheck -->|No| InnerCheck{"is_innermost?"}
    Pad --> InnerCheck
    
    InnerCheck -->|Yes| MainOnly["main_network.forward()"]
    MainOnly --> TrimInner["Trim to original D"]
    TrimInner --> ReturnInner["Return (hidden_states, [])"]
    
    InnerCheck -->|No| EncoderStep["encoder.forward()"]
    EncoderStep --> ResidualComp["Compute residual projection"]
    ResidualComp --> RoutingStep["routing_module.forward()"]
    RoutingStep --> ChunkStep["chunk_layer.forward()"]
    ChunkStep --> MainNetStep["main_network.forward()"]
    MainNetStep --> DeChunkStep["dechunk_layer.forward()"]
    DeChunkStep --> ResidualAdd["Add residual with STE"]
    ResidualAdd --> DecoderStep["decoder.forward()"]
    DecoderStep --> TrimOuter["Trim to original D"]
    TrimOuter --> ReturnOuter["Return (hidden_states, boundary_predictions)"]
```

Sources: [hnet/models/hnet.py:215-258]()

### Inference Step Processing

For autoregressive generation, H-Net implements a specialized `step` method that processes one token at a time while maintaining the hierarchical structure [hnet/models/hnet.py:260-314]().

```mermaid
graph TD
    StepInput["Input: hidden_states (B, 1, D)"] --> StepPadCheck{"pad_dimension?"}
    StepPadCheck -->|Yes| StepPad["Concatenate padding"]
    StepPadCheck -->|No| StepInnerCheck{"is_innermost?"}
    StepPad --> StepInnerCheck
    
    StepInnerCheck -->|Yes| StepMainOnly["main_network.step()"]
    StepMainOnly --> StepTrimInner["Trim to original D"]
    StepTrimInner --> StepReturnInner["Return (hidden_states, [])"]
    
    StepInnerCheck -->|No| StepEncoder["encoder.step()"]
    StepEncoder --> StepResidual["Compute residual projection"]
    StepResidual --> StepRouting["routing_module.step()"]
    StepRouting --> StepChunk["chunk_layer.step()"]
    StepChunk --> StepMainNet["main_network.step()"]
    StepMainNet --> StepDeChunk["dechunk_layer.step()"]
    StepDeChunk --> StepResAdd["Add residual with STE"]
    StepResAdd --> StepDecoder["decoder.step()"]
    StepDecoder --> StepTrimOuter["Trim to original D"]
    StepTrimOuter --> StepReturnOuter["Return (hidden_states, boundary_predictions)"]
```

Sources: [hnet/models/hnet.py:260-314]()

## Configuration and Modularity

### Stage-Based Configuration

H-Net's architecture is highly configurable through the `HNetConfig` system, which defines the hierarchical structure using an `arch_layout` specification [hnet/models/hnet.py:54-58](). The system supports different model dimensions at each stage via the `d_model` list [hnet/models/hnet.py:54]().

```mermaid
graph TD
    Config["hnet.models.config_hnet.HNetConfig"] --> ArchLayout["arch_layout"]
    Config --> DModel["d_model: List[int]"]
    
    ArchLayout --> Stage0["Stage 0 Configuration"]
    ArchLayout --> Stage1["Stage 1 Configuration"]
    
    Stage0 --> Encoder0["Encoder Layout"]
    Stage0 --> MainNet0["Main Network Layout"]
    Stage0 --> Decoder0["Decoder Layout"]
    
    Stage1 --> MainNet1["Main Network Layout (Isotropic)"]
    
    DModel --> Dim0["d_model[0]: Outer stage dimension"]
    DModel --> Dim1["d_model[1]: Inner stage dimension"]
```

Sources: [hnet/models/hnet.py:54-58](), [hnet/models/config_hnet.py]()

### Straight-Through Estimator

H-Net implements a Straight-Through Estimator (`STE`) class for handling discrete boundary decisions during backpropagation [hnet/models/hnet.py:19-31](). The `ste_func` is used in the residual connection to allow gradients to flow through the probability-based gating [hnet/models/hnet.py:108-109]().

```mermaid
graph LR
    Forward["Forward: torch.ones_like(x)"] --> STE["hnet.models.hnet.STE"]
    Backward["Backward: grad_output"] --> STE
    STE --> ResidualFunc["residual_func"]
    ResidualFunc --> Output["out * ste_func(p) + residual"]
```

Sources: [hnet/models/hnet.py:19-31](), [hnet/models/hnet.py:108-109](), [hnet/models/hnet.py:244-246]()

## Memory Management

### Inference Cache Allocation

The system implements sophisticated memory management for inference through a hierarchical cache allocation system via `allocate_inference_cache` [hnet/models/hnet.py:161-213]().

```mermaid
graph TD
    AllocCache["allocate_inference_cache()"] --> InnerCheck2{"is_innermost?"}
    
    InnerCheck2 -->|Yes| InnerAlloc["Allocate main_network_state only"]
    InnerCheck2 -->|No| HierAlloc["Allocate all component states"]
    
    HierAlloc --> EncoderCache["encoder_state"]
    HierAlloc --> RoutingCache["routing_module_state"]
    HierAlloc --> MainNetCache["main_network_state"]
    HierAlloc --> DeChunkCache["dechunk_state"]
    HierAlloc --> DecoderCache["decoder_state"]
    
    EncoderCache --> HNetState["Return HNetState"]
    RoutingCache --> HNetState
    MainNetCache --> HNetState
    DeChunkCache --> HNetState
    DecoderCache --> HNetState
    InnerAlloc --> HNetState
```

Sources: [hnet/models/hnet.py:161-213]()

This hierarchical architecture enables H-Net to process sequences of varying lengths efficiently while maintaining the ability to capture both local and global dependencies through its dynamic chunking mechanism. The modular design allows for easy configuration of different model variants and supports both training and inference scenarios.

---

# Page: Core Model (HNet)

# Core Model (HNet)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [hnet/models/hnet.py](hnet/models/hnet.py)
- [hnet/modules/isotropic.py](hnet/modules/isotropic.py)

</details>



This document covers the `HNet` class, which serves as the core hierarchical sequence model in the H-Net architecture. The `HNet` class implements the main hierarchical processing pipeline with dynamic chunking capabilities and multi-stage recursive structure.

For information about the language model interface wrapper, see [Language Model Interface](3.2). For details on the dynamic chunking mechanism, see [Dynamic Chunking](3.3).

## Architecture Overview

The `HNet` class implements a hierarchical neural network that can operate in two modes: as an innermost layer using `Isotropic` components, or as a hierarchical layer with encoder-decoder structure and dynamic chunking capabilities.

### HNet Class Structure

```mermaid
graph TB
    subgraph "HNet Core Components"
        HNetClass["HNet"]
        HNetState["HNetState"]
        HNetConfig["HNetConfig"]
        
        HNetClass --> HNetState
        HNetClass --> HNetConfig
    end
    
    subgraph "Processing Components"
        Encoder["encoder: Isotropic"]
        MainNetwork["main_network: HNet | Isotropic"]
        Decoder["decoder: Isotropic"]
        
        RoutingModule["routing_module: RoutingModule"]
        ChunkLayer["chunk_layer: ChunkLayer"]
        DeChunkLayer["dechunk_layer: DeChunkLayer"]
        ResidualProj["residual_proj: nn.Linear"]
    end
    
    subgraph "State Management"
        EncoderState["encoder_state: IsotropicInferenceParams"]
        RoutingState["routing_module_state: RoutingModuleState"]
        MainNetworkState["main_network_state: HNetState | IsotropicInferenceParams"]
        DeChunkState["dechunk_state: DeChunkState"]
        DecoderState["decoder_state: IsotropicInferenceParams"]
    end
    
    HNetClass --> Encoder
    HNetClass --> MainNetwork
    HNetClass --> Decoder
    HNetClass --> RoutingModule
    HNetClass --> ChunkLayer
    HNetClass --> DeChunkLayer
    HNetClass --> ResidualProj
    
    HNetState --> EncoderState
    HNetState --> RoutingState
    HNetState --> MainNetworkState
    HNetState --> DeChunkState
    HNetState --> DecoderState
```

Sources: [hnet/models/hnet.py:43-118](), [hnet/models/hnet.py:34-41]()

## Hierarchical Structure

The `HNet` model supports recursive hierarchical processing through its `stage_idx` parameter and `arch_layout` configuration. The model can operate in two distinct modes based on the architecture layout.

### Stage-based Architecture

```mermaid
graph TD
    subgraph "Multi-Stage HNet Architecture"
        Stage0["Stage 0: d_model[0]"]
        Stage1["Stage 1: d_model[1]"]
        Stage2["Stage 2: d_model[2]"]
        
        Stage0 --> Stage1
        Stage1 --> Stage2
    end
    
    subgraph "Architecture Layout Types"
        ThreeComponent["3-Component Layout"]
        OneComponent["1-Component Layout"]
        
        ThreeComponent --> EncoderComp["encoder: Isotropic"]
        ThreeComponent --> MainNetworkComp["main_network: HNet"]
        ThreeComponent --> DecoderComp["decoder: Isotropic"]
        
        OneComponent --> MainNetworkOnly["main_network: Isotropic"]
    end
    
    subgraph "Innermost Detection"
        IsInnermost["is_innermost: bool"]
        ArchLayoutLen["len(arch_layout)"]
        
        ArchLayoutLen --> IsInnermost
        IsInnermost --> ComponentType["Component Type Selection"]
    end
    
    ComponentType --> ThreeComponent
    ComponentType --> OneComponent
```

Sources: [hnet/models/hnet.py:54-95]()

### Dimension Padding

The model supports dimension padding when transitioning between stages with different `d_model` sizes. If the current stage dimension is larger than the previous stage, a `pad_dimension` parameter is initialized to zeros and concatenated during the forward pass.

| Parameter | Type | Purpose |
|-----------|------|---------|
| `pad_dimension` | `nn.Parameter` | Pads input to match higher-dimensional stages |
| `d_model` | `int` | Current stage dimension size |
| `stage_idx` | `int` | Current hierarchical stage index |

Sources: [hnet/models/hnet.py:111-118](), [hnet/models/hnet.py:168-175]()

## Data Flow and Processing

The `HNet` forward pass implements a hierarchical processing pipeline that varies based on whether the model is operating as an innermost layer or hierarchical layer.

### Hierarchical Processing Pipeline

```mermaid
graph TB
    subgraph "Input Processing"
        HiddenStates["hidden_states: Tensor"]
        PadDimension["pad_dimension: Optional[Parameter]"]
        
        HiddenStates --> PadCheck{"pad_dimension exists?"}
        PadCheck --> |Yes| PadConcat["torch.cat(hidden_states, pad_dimension)"]
        PadCheck --> |No| ProcessingCheck{"is_innermost?"}
        PadConcat --> ProcessingCheck
    end
    
    subgraph "Innermost Processing"
        MainNetworkInner["main_network: Isotropic"]
        TrimOutput["hidden_states[..., :D]"]
        
        MainNetworkInner --> TrimOutput
    end
    
    subgraph "Hierarchical Processing"
        EncoderForward["encoder: Isotropic"]
        ResidualProjection["residual_proj: nn.Linear"]
        RoutingModuleForward["routing_module: RoutingModule"]
        ChunkLayerForward["chunk_layer: ChunkLayer"]
        MainNetworkForward["main_network: HNet"]
        DeChunkLayerForward["dechunk_layer: DeChunkLayer"]
        ResidualFunction["residual_func: lambda"]
        DecoderForward["decoder: Isotropic"]
        
        EncoderForward --> ResidualProjection
        EncoderForward --> RoutingModuleForward
        RoutingModuleForward --> ChunkLayerForward
        ChunkLayerForward --> MainNetworkForward
        MainNetworkForward --> DeChunkLayerForward
        DeChunkLayerForward --> ResidualFunction
        ResidualProjection --> ResidualFunction
        ResidualFunction --> DecoderForward
    end
    
    ProcessingCheck --> |Yes| MainNetworkInner
    ProcessingCheck --> |No| EncoderForward
    
    DecoderForward --> OutputTrim["hidden_states[..., :D]"]
    TrimOutput --> Return["return hidden_states, boundary_predictions"]
    OutputTrim --> Return
```

Sources: [hnet/models/hnet.py:163-261]()

### Straight-Through Estimator (STE)

The model uses a custom `STE` function for gradient handling in the hierarchical processing, specifically for the boundary probability selection. The `ste_func` returns `torch.ones_like(x)` in the forward pass but passes the gradient unchanged in the backward pass.

```mermaid
graph LR
    subgraph "STE Function"
        STEForward["STE.forward(x)"]
        STEBackward["STE.backward(grad_output)"]
        STEFunc["ste_func(x)"]
        
        STEForward --> OnesLike["torch.ones_like(x)"]
        STEBackward --> PassGrad["grad_x = grad_output"]
        STEFunc --> STEForward
    end
    
    subgraph "Usage in HNet"
        SelectedProbs["selected_probs = ste_func(boundary_probs)"]
        ResidualFunc["residual_func(out, residual, selected_probs)"]
        
        SelectedProbs --> ResidualFunc
    end
```

Sources: [hnet/models/hnet.py:20-31](), [hnet/models/hnet.py:109](), [hnet/models/hnet.py:246]()

## State Management

The `HNet` model uses the `HNetState` dataclass to manage inference state across hierarchical components.

### HNetState Structure

```mermaid
graph TB
    subgraph "HNetState Dataclass"
        HNetStateClass["HNetState"]
        
        EncoderStateField["encoder_state: Optional[IsotropicInferenceParams]"]
        RoutingStateField["routing_module_state: Optional[RoutingModuleState]"]
        MainNetworkStateField["main_network_state: Optional[Union[HNetState, IsotropicInferenceParams]]"]
        DeChunkStateField["dechunk_state: Optional[DeChunkState]"]
        DecoderStateField["decoder_state: Optional[IsotropicInferenceParams]"]
        
        HNetStateClass --> EncoderStateField
        HNetStateClass --> RoutingStateField
        HNetStateClass --> MainNetworkStateField
        HNetStateClass --> DeChunkStateField
        HNetStateClass --> DecoderStateField
    end
    
    subgraph "State Allocation"
        AllocateCache["allocate_inference_cache()"]
        InnerMostAlloc["Innermost: main_network state only"]
        HierarchicalAlloc["Hierarchical: all component states"]
        
        AllocateCache --> InnerMostAlloc
        AllocateCache --> HierarchicalAlloc
    end
```

Sources: [hnet/models/hnet.py:34-41](), [hnet/models/hnet.py:161-213]()

## Inference Modes

The `HNet` model supports two inference modes: batch forward processing and step-by-step processing.

### Forward vs Step Processing

| Method | Use Case | State Management | Output |
|--------|----------|------------------|--------|
| `forward()` | Batch processing | Uses `inference_params` | `(hidden_states, boundary_predictions)` |
| `step()` | Auto-regressive generation | Updates `inference_params` in-place | `(hidden_states, boundary_predictions)` |

### Step Processing Pipeline

The `step` method processes a single token at a time, maintaining state across calls via the `HNetState` object.

```mermaid
graph TB
    subgraph "Step Processing Flow"
        StepInput["step(hidden_states, inference_params)"]
        PadDimensionStep["Dimension padding if needed"]
        
        StepInput --> PadDimensionStep
        PadDimensionStep --> InnermostCheck{"is_innermost?"}
    end
    
    subgraph "Innermost Step"
        MainNetworkStep["main_network.step()"]
        TrimOutputStep["Trim to original dimension"]
        
        MainNetworkStep --> TrimOutputStep
    end
    
    subgraph "Hierarchical Step"
        EncoderStep["encoder.step()"]
        ResidualProjStep["residual_proj()"]
        RoutingModuleStep["routing_module.step()"]
        ChunkLayerStep["chunk_layer.step()"]
        MainNetworkStepHier["main_network.step()"]
        DeChunkLayerStep["dechunk_layer.step()"]
        ResidualFuncStep["residual_func()"]
        DecoderStep["decoder.step()"]
        
        EncoderStep --> ResidualProjStep
        EncoderStep --> RoutingModuleStep
        RoutingModuleStep --> ChunkLayerStep
        ChunkLayerStep --> MainNetworkStepHier
        MainNetworkStepHier --> DeChunkLayerStep
        DeChunkLayerStep --> ResidualFuncStep
        ResidualProjStep --> ResidualFuncStep
        ResidualFuncStep --> DecoderStep
    end
    
    InnermostCheck --> |Yes| MainNetworkStep
    InnermostCheck --> |No| EncoderStep
    
    DecoderStep --> FinalTrim["Trim to original dimension"]
    TrimOutputStep --> ReturnStep["return hidden_states, boundary_predictions"]
    FinalTrim --> ReturnStep
```

Sources: [hnet/models/hnet.py:263-317]()

## Key Design Patterns

The `HNet` implementation demonstrates several important design patterns:

1. **Recursive Architecture**: The `main_network` can be either another `HNet` instance or an `Isotropic` component [hnet/models/hnet.py:85-95]().
2. **Conditional Processing**: Different processing paths based on the `is_innermost` flag [hnet/models/hnet.py:62-67]().
3. **State Management**: Comprehensive state tracking for inference caching using `HNetState` [hnet/models/hnet.py:34-41]().
4. **Dimension Management**: Automatic padding and trimming for multi-stage processing using `pad_dimension` [hnet/models/hnet.py:111-118]().
5. **Gradient Flow**: Custom `STE` function for hierarchical gradient handling during training [hnet/models/hnet.py:20-31]().

Sources: [hnet/models/hnet.py:1-317]()

---

# Page: Language Model Interface

# Language Model Interface

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [hnet/__init__.py](hnet/__init__.py)
- [hnet/models/__init__.py](hnet/models/__init__.py)
- [hnet/models/mixer_seq.py](hnet/models/mixer_seq.py)

</details>



## Purpose and Scope

This document describes the `HNetForCausalLM` class, which provides a standard language model interface for H-Net's hierarchical sequence modeling architecture. This wrapper adapts the core HNet model for causal language modeling tasks such as text generation and autoregressive sequence prediction. It handles token embeddings, weight tying, inference cache management, and provides a structured output format compatible with generation utilities.

For information about the underlying HNet architecture, see [Core Model (HNet)](#3.1). For configuration details, see [Configuration Classes](#4.1). For practical text generation usage, see [Text Generation](#6.1).

## Overview

The `HNetForCausalLM` class serves as the primary interface for using H-Net models in language modeling applications. It wraps the core `HNet` architecture with standard language modeling components including token embeddings and a language model head for vocabulary prediction. It also inherits from `GenerationMixin` to support standard sampling and beam search routines [hnet/models/mixer_seq.py:22]().

Sources: [hnet/models/mixer_seq.py:22-49]()

## Architecture Components

### Core Structure

The `HNetForCausalLM` class consists of three main components:

| Component | Purpose | Implementation |
|-----------|---------|----------------|
| `embeddings` | Token to vector conversion | `nn.Embedding` layer [hnet/models/mixer_seq.py:39]() |
| `backbone` | Hierarchical sequence processing | `HNet` instance [hnet/models/mixer_seq.py:41]() |
| `lm_head` | Vocabulary prediction | `nn.Linear` layer [hnet/models/mixer_seq.py:48]() |

### Component Relationships

```mermaid
graph TB
    subgraph "HNetForCausalLM [hnet/models/mixer_seq.py]"
        INPUT_IDS["input_ids"]
        EMBEDDINGS["embeddings<br/>nn.Embedding"]
        BACKBONE["backbone<br/>HNet"]
        LM_HEAD["lm_head<br/>nn.Linear"]
        LOGITS["logits"]
    end
    
    subgraph "HNet Backbone [hnet/models/hnet.py]"
        ROUTING["RoutingModule"]
        CHUNKING["ChunkLayer"]
        PROCESSING["Hierarchical Processing"]
        DECHUNKING["DeChunkLayer"]
    end
    
    INPUT_IDS --> EMBEDDINGS
    EMBEDDINGS --> BACKBONE
    BACKBONE --> LM_HEAD
    LM_HEAD --> LOGITS
    
    BACKBONE --> ROUTING
    ROUTING --> CHUNKING
    CHUNKING --> PROCESSING
    PROCESSING --> DECHUNKING
```

Sources: [hnet/models/mixer_seq.py:37-49](), [hnet/models/hnet.py:6-7]()

### Weight Tying and Optimization

The model supports optional weight tying between the input embeddings and output language model head [hnet/models/mixer_seq.py:51-53](). Additionally, it provides a utility `apply_lr_multiplier` to set specific learning rate multipliers for different stages of the hierarchy, including the embeddings and LM head [hnet/models/mixer_seq.py:64-77]().

```mermaid
graph LR
    EMBEDDINGS["embeddings.weight"]
    LM_HEAD["lm_head.weight"]
    CONFIG["config.tie_embeddings"]
    
    CONFIG --> WEIGHT_TYING["tie_weights()"]
    WEIGHT_TYING --> EMBEDDINGS
    WEIGHT_TYING --> LM_HEAD
    
    EMBEDDINGS -.->|"tied to"| LM_HEAD
```

Sources: [hnet/models/mixer_seq.py:51-53](), [hnet/models/mixer_seq.py:64-77]()

## Forward Pass and Data Flow

### Sequence Processing Modes

The `forward` method handles two primary modes of operation based on the presence of a mask:

1.  **Packed Mode**: When `mask` is `None`, the model assumes a packed sequence format. It flattens the input along batch and sequence dimensions and computes cumulative sequence lengths (`cu_seqlens`) [hnet/models/mixer_seq.py:104-110]().
2.  **Standard Mode**: When a mask is provided, it passes the mask directly to the backbone for processing [hnet/models/mixer_seq.py:111-121]().

```mermaid
graph TB
    subgraph "Input Processing [hnet/models/mixer_seq.py]"
        INPUT_IDS["input_ids<br/>(B, L)"]
        EMBEDDINGS_LAYER["embeddings"]
        HIDDEN_STATES["hidden_states<br/>(B, L, D)"]
    end
    
    subgraph "Sequence Processing Mode"
        PACKED_CHECK{"mask is None?"}
        PACKED_MODE["Packed Mode<br/>flatten(0,1)<br/>compute cu_seqlens"]
        STANDARD_MODE["Standard Mode<br/>with mask"]
    end
    
    subgraph "HNet Backbone"
        BACKBONE_CALL["backbone.forward()"]
        HIDDEN_OUTPUT["hidden_states"]
        BPRED_OUTPUT["bpred_output"]
    end
    
    subgraph "Output Generation"
        RESHAPE["reshape to (B, L, D)"]
        LAST_TOKENS{"num_last_tokens > 0?"}
        SLICE["slice last tokens"]
        LM_HEAD_LAYER["lm_head"]
        FINAL_LOGITS["logits"]
    end
    
    INPUT_IDS --> EMBEDDINGS_LAYER
    EMBEDDINGS_LAYER --> HIDDEN_STATES
    HIDDEN_STATES --> PACKED_CHECK
    PACKED_CHECK -->|"Yes"| PACKED_MODE
    PACKED_CHECK -->|"No"| STANDARD_MODE
    PACKED_MODE --> BACKBONE_CALL
    STANDARD_MODE --> BACKBONE_CALL
    BACKBONE_CALL --> HIDDEN_OUTPUT
    BACKBONE_CALL --> BPRED_OUTPUT
    HIDDEN_OUTPUT --> RESHAPE
    RESHAPE --> LAST_TOKENS
    LAST_TOKENS -->|"Yes"| SLICE
    LAST_TOKENS -->|"No"| LM_HEAD_LAYER
    SLICE --> LM_HEAD_LAYER
    LM_HEAD_LAYER --> FINAL_LOGITS
```

Sources: [hnet/models/mixer_seq.py:83-129]()

## Generation and Inference

### Inference Cache Management

To support efficient autoregressive generation, the model exposes `allocate_inference_cache`, which delegates to the `backbone` to initialize the `HNetState` [hnet/models/mixer_seq.py:78-81]().

### Step-by-Step Generation

The `step` method is designed for single-token autoregressive updates. It takes the current `input_ids` and the `inference_params` (state), returning the logits and updated state [hnet/models/mixer_seq.py:139-154](). Note that the current implementation is optimized for a batch size of 1 [hnet/models/mixer_seq.py:141-143]().

Sources: [hnet/models/mixer_seq.py:78-81](), [hnet/models/mixer_seq.py:139-154]()

## Output Structure

### CausalLMOutput

The model returns a `CausalLMOutput` dataclass (or namedtuple in the return statement) containing:

| Field | Type | Description |
|-------|------|-------------|
| `logits` | `torch.Tensor` | Next token predictions [hnet/models/mixer_seq.py:17]() |
| `bpred_output` | `list[RoutingModuleOutput]` | Boundary predictions from the `RoutingModule` [hnet/models/mixer_seq.py:18]() |
| `inference_params` | `HNetState` | The KV cache and SSM states [hnet/models/mixer_seq.py:19]() |

```mermaid
graph LR
    subgraph "CausalLMOutput [hnet/models/mixer_seq.py]"
        LOGITS["logits<br/>torch.Tensor"]
        BPRED["bpred_output<br/>list[RoutingModuleOutput]"]
        INFERENCE["inference_params<br/>HNetState"]
    end
    
    subgraph "Usage Context"
        SAMPLING["GenerationMixin / generate.py"]
        BOUNDARY_ANALYSIS["Boundary Visualization"]
        STATE_TRACKING["Autoregressive Loop"]
    end
    
    LOGITS --> SAMPLING
    BPRED --> BOUNDARY_ANALYSIS
    INFERENCE --> STATE_TRACKING
```

Sources: [hnet/models/mixer_seq.py:15-20](), [hnet/models/mixer_seq.py:130-137]()

## Configuration and Initialization

### Constructor and Initialization

The model is initialized using an `HNetConfig` object. It maps the configuration's `d_model[0]` to the embedding and head dimension [hnet/models/mixer_seq.py:32](). The `init_weights` method provides specific initialization schemes for embeddings (normal with std 1.0) and linear layers (normal with std 0.02) [hnet/models/mixer_seq.py:55-62]().

Sources: [hnet/models/mixer_seq.py:23-49](), [hnet/models/mixer_seq.py:55-62]()

---

# Page: Dynamic Chunking

# Dynamic Chunking

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [hnet/models/hnet.py](hnet/models/hnet.py)
- [hnet/modules/dc.py](hnet/modules/dc.py)

</details>



Dynamic Chunking is H-Net's core innovation for hierarchical sequence processing. It enables the model to adaptively segment input sequences into meaningful chunks and then reconstruct them after processing. This mechanism allows H-Net to handle sequences of varying lengths efficiently while maintaining contextual relationships across chunk boundaries.

For information about the overall H-Net architecture, see [Architecture](#3). For details on the specific processing modules that operate on chunks, see [Core Modules](#5).

## System Overview

The Dynamic Chunking system consists of three primary components that work together to segment and reconstruct sequences:

- **RoutingModule**: Detects chunk boundaries using cosine similarity between adjacent tokens.
- **ChunkLayer**: Segments sequences into variable-length chunks based on detected boundaries.
- **DeChunkLayer**: Reconstructs the original sequence from processed chunks using exponential moving average (EMA).

### Dynamic Chunking Architecture

```mermaid
graph TB
    subgraph "Input Processing"
        INPUT["Input Sequence<br/>(B, L, D)"]
    end
    
    subgraph "Dynamic Chunking Pipeline"
        ROUTING["RoutingModule<br/>(hnet/modules/dc.py)"]
        CHUNK["ChunkLayer<br/>(hnet/modules/dc.py)"]
        PROCESS["Processing Modules<br/>(hnet/modules/isotropic.py)"]
        DECHUNK["DeChunkLayer<br/>(hnet/modules/dc.py)"]
    end
    
    subgraph "Outputs"
        OUTPUT["Reconstructed Sequence<br/>(B, L, D)"]
        BOUNDARY_MASK["boundary_mask<br/>(B, L)"]
        BOUNDARY_PROB["boundary_prob<br/>(B, L, 2)"]
    end
    
    INPUT --> ROUTING
    ROUTING --> CHUNK
    ROUTING --> BOUNDARY_MASK
    ROUTING --> BOUNDARY_PROB
    CHUNK --> PROCESS
    PROCESS --> DECHUNK
    BOUNDARY_MASK --> CHUNK
    BOUNDARY_MASK --> DECHUNK
    BOUNDARY_PROB --> DECHUNK
    DECHUNK --> OUTPUT
```

**Sources:** [hnet/modules/dc.py:1-337](), [hnet/models/hnet.py:98-100]()

## RoutingModule

The `RoutingModule` class implements boundary detection using cosine similarity between consecutive tokens. It determines where sequences should be segmented by comparing the similarity of adjacent hidden states.

### Boundary Detection Process

```mermaid
graph LR
    subgraph "RoutingModule Components"
        Q_PROJ["q_proj_layer<br/>(nn.Linear)"]
        K_PROJ["k_proj_layer<br/>(nn.Linear)"]
        COSINE["torch.einsum<br/>Cosine Similarity"]
        BOUNDARY["boundary_prob<br/>Calculation"]
    end
    
    subgraph "Input Processing"
        HIDDEN_T["hidden_states[:, :-1]"]
        HIDDEN_T1["hidden_states[:, 1:]"]
    end
    
    subgraph "Output"
        PROBS["boundary_prob<br/>(B, L, 2)"]
        MASK["boundary_mask<br/>(B, L)"]
        SELECTED["selected_probs<br/>(B, L, 1)"]
    end
    
    HIDDEN_T --> Q_PROJ
    HIDDEN_T1 --> K_PROJ
    Q_PROJ --> COSINE
    K_PROJ --> COSINE
    COSINE --> BOUNDARY
    BOUNDARY --> PROBS
    BOUNDARY --> MASK
    BOUNDARY --> SELECTED
```

The boundary detection algorithm follows these steps:

1. **Projection**: Apply learned linear transformations `q_proj_layer` and `k_proj_layer` to current and next tokens [hnet/modules/dc.py:86-90]().
2. **Normalization**: Normalize the projected representations using `F.normalize` [hnet/modules/dc.py:88-89]().
3. **Similarity**: Compute cosine similarity via `torch.einsum` [hnet/modules/dc.py:86-90]().
4. **Boundary Probability**: Convert similarity to boundary probability using `torch.clamp(((1 - cos_sim) / 2), min=0.0, max=1.0)` [hnet/modules/dc.py:92]().
5. **Selection**: Generate binary boundary decisions via `torch.argmax` on the 2nd dimension of `boundary_prob` [hnet/modules/dc.py:104]().

### Key Implementation Details

The `RoutingModule` initializes its projection layers as identity matrices and marks them with `_no_reinit = True` to prevent reinitialization during model loading [hnet/modules/dc.py:55-59](). This ensures consistent boundary detection behavior.

For the first token in each sequence, the boundary probability is forced to 1.0 using `F.pad`, guaranteeing that every sequence begins with a chunk boundary [hnet/modules/dc.py:94-96]().

**Sources:** [hnet/modules/dc.py:47-164]()

## ChunkLayer 

The `ChunkLayer` class performs sequence segmentation based on the `boundary_mask` produced by the `RoutingModule`. It extracts tokens marked as boundaries and reorganizes them into a compact format for hierarchical processing.

### Segmentation Algorithm

```mermaid
graph TD
    subgraph "Input Data"
        HIDDEN["hidden_states<br/>(B, L, D)"]
        BOUNDARY["boundary_mask<br/>(B, L)"]
    end
    
    subgraph "Chunking Logic (hnet/modules/dc.py)"
        SELECTION["Token Selection<br/>(hidden_states[boundary_mask])"]
        SORTING["Index Sorting<br/>(torch.sort)"]
        COMPACTION["Sequence Compaction<br/>(torch.gather)"]
    end
    
    subgraph "Output Format"
        NEXT_HIDDEN["next_hidden_states<br/>(B, M, D)"]
        NEXT_MASK["next_mask<br/>(B, M)"]
        NEXT_SEQLEN["next_max_seqlen<br/>int"]
    end
    
    HIDDEN --> SELECTION
    BOUNDARY --> SELECTION
    SELECTION --> SORTING
    SORTING --> COMPACTION
    COMPACTION --> NEXT_HIDDEN
    COMPACTION --> NEXT_MASK
    COMPACTION --> NEXT_SEQLEN
```

The `ChunkLayer` supports both standard batched processing and packed sequence processing via `cu_seqlens`. In packed mode, it extracts boundary tokens directly using boolean indexing [hnet/modules/dc.py:175]() and updates cumulative sequence lengths using `cumsum` [hnet/modules/dc.py:176-178]().

For standard batched processing, it uses an index sorting approach:
1. Create token indices where non-boundary tokens get high values [hnet/modules/dc.py:188-191]().
2. Use `torch.sort` to move boundary tokens to the front [hnet/modules/dc.py:192]().
3. Gather tokens according to sorted indices using `torch.gather` [hnet/modules/dc.py:193-195]().
4. Generate `next_mask` for valid positions in the compacted sequence [hnet/modules/dc.py:202-204]().

**Sources:** [hnet/modules/dc.py:167-211]()

## DeChunkLayer

The `DeChunkLayer` class reconstructs the original sequence from processed chunks using an exponential moving average (EMA) approach. It leverages the Mamba2 kernel for efficient computation across the sequence.

### EMA Reconstruction Process

```mermaid
graph TB
    subgraph "Input Components"
        CHUNK_HIDDEN["Chunked Hidden States<br/>(B, M, D)"]
        BOUNDARY_MASK_DC["boundary_mask<br/>(B, L)"]
        BOUNDARY_PROB_DC["boundary_prob<br/>(B, L, 2)"]
    end
    
    subgraph "EMA Parameters"
        P_CALC["p = boundary_prob[..., 1]"]
        DT_CALC["dt = log(1/(1-p))"]
        X_CALC["x = hidden_states / dt"]
    end
    
    subgraph "Mamba2 Integration"
        MAMBA_SCAN["mamba_chunk_scan_combined"]
        REARRANGE["rearrange (einops)"]
    end
    
    subgraph "Output Reconstruction"
        PLUG_BACK["torch.scatter / index_put_"]
        FINAL_OUT["Reconstructed Sequence<br/>(B, L, D)"]
    end
    
    CHUNK_HIDDEN --> X_CALC
    BOUNDARY_PROB_DC --> P_CALC
    P_CALC --> DT_CALC
    DT_CALC --> X_CALC
    X_CALC --> REARRANGE
    REARRANGE --> MAMBA_SCAN
    MAMBA_SCAN --> PLUG_BACK
    BOUNDARY_MASK_DC --> PLUG_BACK
    PLUG_BACK --> FINAL_OUT
```

### EMA Mathematics and Mamba Kernel

The reconstruction uses exponential moving average with the boundary probability as the mixing coefficient. The `DeChunkLayer` reuses the optimized Mamba2 kernel `mamba_chunk_scan_combined` [hnet/modules/dc.py:9]() for efficient computation by treating the EMA as a special case of the state space model formulation:

- **Delta Time (`dt`)**: Calculated as `torch.log(1 / (1 - p))` where `p` is the boundary probability [hnet/modules/dc.py:277]().
- **Scaled Input (`x`)**: The input hidden states are scaled by `dt` [hnet/modules/dc.py:278]().
- **Mamba Scan**: The kernel computes the prefix-sum-like EMA where the "A" parameter is set to -1.0 [hnet/modules/dc.py:284-294]().

After the EMA is computed at the boundary positions, the values are "scattered" back to their original sequence positions. Tokens between boundaries retain the value of the most recent boundary token, effectively performing a zero-order hold (ZOH) until the next boundary [hnet/modules/dc.py:261-266]().

**Sources:** [hnet/modules/dc.py:213-337]()

## Data Flow Integration

The Dynamic Chunking system integrates with the `HNet` class through the residual stream and hierarchical recursion.

### Residual Connection and STE

In `HNet`, the output of the dechunking layer is added back to the residual stream using a Straight-Through Estimator (STE) [hnet/models/hnet.py:20-31](). This allows gradients to flow through the discrete boundary decisions:

- **Residual Function**: `out * ste_func(p) + residual` [hnet/models/hnet.py:109]().
- **Residual Projection**: A `residual_proj` linear layer is used to transform the output before addition, initialized to zero to facilitate identity mapping at the start of training [hnet/models/hnet.py:103-107]().

### Inference State Management

For incremental generation, the system maintains inference states defined in `hnet/modules/dc.py`:

- **RoutingModuleState**: Tracks `has_seen_tokens` and `last_hidden_state` to compute cosine similarity for the next token [hnet/modules/dc.py:22-33]().
- **DeChunkState**: Maintains `last_value` for EMA continuation across steps [hnet/modules/dc.py:36-45]().

The `step` methods in `RoutingModule` [hnet/modules/dc.py:140-164]() and `DeChunkLayer` [hnet/modules/dc.py:315-336]() handle single-token processing during generation.

**Sources:** [hnet/models/hnet.py:20-110](), [hnet/modules/dc.py:22-45](), [hnet/modules/dc.py:140-164](), [hnet/modules/dc.py:315-336]()

---

# Page: Configuration System

# Configuration System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [configs/hnet_2stage_XL.json](configs/hnet_2stage_XL.json)
- [hnet/models/config_hnet.py](hnet/models/config_hnet.py)

</details>



This document explains how H-Net models are configured and parameterized through the configuration system. The configuration system defines the architectural parameters, model dimensions, and component-specific settings that control how H-Net models are constructed and behave.

For detailed information about the configuration classes themselves, see [Configuration Classes](#4.1). For information about specific model variants and their configurations, see [Model Variants](#4.2). For understanding how these configurations are used in the core architecture, see [Architecture](#3).

## Configuration Architecture

H-Net uses a hierarchical configuration system built on Python dataclasses that define model architecture, attention mechanisms, and state space model parameters.

```mermaid
graph TD
    subgraph "Configuration Hierarchy"
        HNetConfig["HNetConfig<br/>Main Configuration"]
        AttnConfig["AttnConfig<br/>Attention Parameters"]
        SSMConfig["SSMConfig<br/>State Space Model Parameters"]
    end
    
    subgraph "Core Parameters"
        arch_layout["arch_layout<br/>Architecture Definition"]
        d_model["d_model<br/>Model Dimensions"]
        d_intermediate["d_intermediate<br/>FFN Dimensions"]
        vocab_size["vocab_size<br/>Vocabulary Size"]
        tie_embeddings["tie_embeddings<br/>Embedding Tying"]
    end
    
    subgraph "Attention Parameters"
        num_heads["num_heads<br/>Multi-Head Attention"]
        rotary_emb_dim["rotary_emb_dim<br/>Rotary Embedding Dims"]
        window_size["window_size<br/>Attention Window"]
    end
    
    subgraph "SSM Parameters"
        d_conv["d_conv<br/>Convolution Dimension"]
        expand["expand<br/>Expansion Factor"]
        d_state["d_state<br/>State Dimension"]
        chunk_size["chunk_size<br/>Chunking Size"]
    end
    
    HNetConfig --> arch_layout
    HNetConfig --> d_model
    HNetConfig --> d_intermediate
    HNetConfig --> vocab_size
    HNetConfig --> tie_embeddings
    HNetConfig --> AttnConfig
    HNetConfig --> SSMConfig
    
    AttnConfig --> num_heads
    AttnConfig --> rotary_emb_dim
    AttnConfig --> window_size
    
    SSMConfig --> d_conv
    SSMConfig --> expand
    SSMConfig --> d_state
    SSMConfig --> chunk_size
```

Sources: [hnet/models/config_hnet.py:5-32]()

## Configuration Flow

The configuration system flows from JSON configuration files to model instantiation through the configuration classes. The `arch_layout` field is particularly important as it defines the recursive nesting of the model.

```mermaid
graph LR
    subgraph "JSON Configuration"
        JSON["hnet_2stage_XL.json"]
    end
    
    subgraph "Code Entity Space"
        HNetConfig["HNetConfig"]
        AttnConfig["AttnConfig"]
        SSMConfig["SSMConfig"]
    end
    
    subgraph "Model Space"
        HNet["HNet Class"]
        HNetForCausalLM["HNetForCausalLM Class"]
    end
    
    JSON -- "parsed into" --> HNetConfig
    HNetConfig -- "contains" --> AttnConfig
    HNetConfig -- "contains" --> SSMConfig
    HNetConfig -- "initializes" --> HNet
    HNet -- "wrapped by" --> HNetForCausalLM
```

Sources: [configs/hnet_2stage_XL.json:1-18](), [hnet/models/config_hnet.py:6-31]()

## Configuration Parameters

### Core Model Parameters
The `HNetConfig` class serves as the primary entry point for model definition.

| Parameter | Type | Description |
|-----------|------|-------------|
| `arch_layout` | `List[Union[str, List]]` | Defines the hierarchical architecture layout (e.g., `["m4", ["T1m4", ["T27"], "m4T1"], "m4"]`) |
| `d_model` | `List[int]` | Model dimensions for each hierarchy stage |
| `d_intermediate` | `List[int]` | Intermediate dimensions for FFNs; `0` indicates no FFN is used |
| `vocab_size` | `int` | Vocabulary size (default: 256 for ByteTokenizer) |
| `tie_embeddings` | `bool` | Whether to tie input and output embeddings |

Sources: [hnet/models/config_hnet.py:23-31](), [configs/hnet_2stage_XL.json:2-5]()

### Attention Configuration
Defined in the `AttnConfig` dataclass, these parameters control the behavior of `CausalMHA` layers.

| Parameter | Type | Description |
|-----------|------|-------------|
| `num_heads` | `List` | Number of attention heads per stage |
| `rotary_emb_dim` | `List` | Rotary embedding dimensions per stage |
| `window_size` | `List` | Attention window sizes; `-1` indicates global attention |

Sources: [hnet/models/config_hnet.py:6-11](), [configs/hnet_2stage_XL.json:12-16]()

### State Space Model Configuration
Defined in the `SSMConfig` dataclass, these parameters are passed to the `Mamba2Wrapper` and underlying kernels.

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `d_conv` | `int` | 4 | Convolution dimension |
| `expand` | `int` | 2 | Expansion factor |
| `d_state` | `int` | 128 | State dimension |
| `chunk_size` | `int` | 256 | Internal chunking size for Mamba kernels |

Sources: [hnet/models/config_hnet.py:14-20](), [configs/hnet_2stage_XL.json:6-11]()

## Model Variants

H-Net supports multiple model variants defined through different configuration files. The variants differ primarily in their `arch_layout` and scaling parameters.

- **1-stage**: A single hierarchical stage (e.g., one level of chunking/dechunking).
- **2-stage**: Dual hierarchical stages for deeper temporal abstraction (e.g., `hnet_2stage_XL`).
- **L (Large)**: Compute-matched to GPT-3 Large architectures.
- **XL (Extra Large)**: Compute-matched to GPT-3 XL architectures.
- **Specialized**: Variants for Chinese language and Code (GitHub) data.

For a complete list of variants and their specific `arch_layout` structures, see [Model Variants](#4.2).

Sources: [configs/hnet_2stage_XL.json:2-4]()

---

# Page: Configuration Classes

# Configuration Classes

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [hnet/models/config_hnet.py](hnet/models/config_hnet.py)
- [hnet/modules/utils.py](hnet/modules/utils.py)

</details>



This document details the configuration classes used to define H-Net model architectures and their parameters. These classes provide a structured way to specify model dimensions, attention mechanisms, state space model settings, and architectural layouts for different H-Net variants.

For information about the specific model variants and their configurations, see [Model Variants](#4.2). For details on how these configurations are used in the core model implementation, see [Core Model (HNet)](#3.1).

## Configuration System Overview

The H-Net configuration system consists of three main dataclasses that work together to define model specifications:

```mermaid
graph TD
    subgraph "Configuration Classes"
        HNetConfig["HNetConfig (hnet/models/config_hnet.py)"]
        AttnConfig["AttnConfig (hnet/models/config_hnet.py)"]
        SSMConfig["SSMConfig (hnet/models/config_hnet.py)"]
    end

    HNetConfig -->|"ssm_cfg"| SSMConfig
    HNetConfig -->|"attn_cfg"| AttnConfig
    
    HNetConfig -->|"arch_layout"| layout["arch_layout (List[Union[str, List]])"]
    HNetConfig -->|"d_model"| dmodel["d_model (List[int])"]
    HNetConfig -->|"d_intermediate"| dinter["d_intermediate (List[int])"]
    
    AttnConfig -->|"num_heads"| heads["num_heads (List)"]
    SSMConfig -->|"d_state"| dstate["d_state (int)"]
```

Sources: [hnet/models/config_hnet.py:5-32]()

## HNetConfig Class

The `HNetConfig` class serves as the primary configuration container for H-Net models, defining the overall architecture and referencing specialized configurations for attention and state space components.

### Core Parameters

| Parameter | Type | Description |
|-----------|------|-------------|
| `arch_layout` | `List[Union[str, List]]` | Specifies the hierarchical architecture layout and component types (e.g., 'm', 'a', or nested lists for stages) |
| `d_model` | `List[int]` | Model dimensions for each layer or stage |
| `d_intermediate` | `List[int]` | Intermediate dimensions for feed-forward networks (0 indicates no FFN) |
| `vocab_size` | `int` | Size of the vocabulary (default: 256) |
| `tie_embeddings` | `bool` | Whether to tie input and output embeddings (default: False) |

### Nested Configuration Objects

The `HNetConfig` class contains two nested configuration objects:

- `ssm_cfg`: An `SSMConfig` instance for state space model parameters [hnet/models/config_hnet.py:29]().
- `attn_cfg`: An `AttnConfig` instance for attention mechanism parameters [hnet/models/config_hnet.py:30]().

Sources: [hnet/models/config_hnet.py:23-32]()

## AttnConfig Class

The `AttnConfig` class defines parameters for the attention mechanisms used in H-Net models. All parameters are lists to support layer-wise or stage-wise configuration.

### Parameters

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `num_heads` | `List` | `[]` | Number of attention heads for each layer |
| `rotary_emb_dim` | `List` | `[]` | Dimensions for rotary positional embeddings |
| `window_size` | `List` | `[]` | Sliding window sizes for attention mechanisms |

The list-based structure allows different attention configurations for different layers or stages in the hierarchical architecture.

Sources: [hnet/models/config_hnet.py:5-11]()

## SSMConfig Class

The `SSMConfig` class specifies parameters for the state space model components integrated into H-Net. Unlike `AttnConfig`, this uses fixed values that apply globally to all SSM components.

### Parameters

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `d_conv` | `int` | `4` | Convolution dimension for state space processing |
| `expand` | `int` | `2` | Expansion factor for internal dimensions |
| `d_state` | `int` | `128` | State dimension for the state space model |
| `chunk_size` | `int` | `256` | Chunk size for processing sequences |

The `chunk_size` parameter is particularly important as it relates to H-Net's dynamic chunking mechanism, defining the default chunk size for sequence segmentation.

Sources: [hnet/models/config_hnet.py:13-20]()

## Utility Functions

The configuration system is supported by utility functions in `hnet/modules/utils.py` that handle the distribution of configuration parameters across different stages of the model.

### `get_stage_cfg`
This function extracts configuration values for a specific stage. If a field in the config dataclass is a list, it selects the element at `stage_idx`; otherwise, it returns the global value.

```python
def get_stage_cfg(cfg, stage_idx):
    return {
        k: v[stage_idx] if isinstance(v, list) else v for k, v in asdict(cfg).items()
    }
```
[hnet/modules/utils.py:14-17]()

### `apply_optimization_params`
This utility annotates `torch.Tensor` parameters with an `_optim` attribute, which is used to pass specific optimization settings (like learning rates for SSM parameters) to the optimizer.

Sources: [hnet/modules/utils.py:14-34]()

## Configuration Integration

The configuration classes work together to define the complete model specification, with the hierarchy flowing from `HNetConfig` down to the specialized modules:

```mermaid
graph TD
    subgraph "Logic Space"
        JSON["JSON Config File"]
        ConfigObj["HNetConfig Instance"]
        StageCfg["Stage-Specific Config"]
    end

    subgraph "Code Entity Space"
        HNet["HNet (hnet/models/hnet.py)"]
        Block["Block (hnet/modules/block.py)"]
        Mamba["Mamba2Wrapper (hnet/modules/block.py)"]
        MHA["CausalMHA (hnet/modules/mha.py)"]
    end

    JSON -->|"load"| ConfigObj
    ConfigObj -->|"get_stage_cfg()"| StageCfg
    StageCfg -->|"d_model"| Block
    ConfigObj -->|"ssm_cfg"| Mamba
    ConfigObj -->|"attn_cfg"| MHA
    ConfigObj -->|"arch_layout"| HNet
```

Sources: [hnet/models/config_hnet.py:1-32](), [hnet/modules/utils.py:14-17]()

## Dataclass Implementation

All configuration classes are implemented as Python dataclasses with `field(default_factory=...)` for mutable defaults:

- **List fields**: Use `field(default_factory=list)` to avoid shared mutable defaults [hnet/models/config_hnet.py:8-10]().
- **Object fields**: Use `field(default_factory=ClassName)` for nested configuration objects [hnet/models/config_hnet.py:29-30]().
- **Primitive fields**: Use direct assignment for immutable defaults [hnet/models/config_hnet.py:16-19]().

This pattern ensures that each configuration instance has its own independent field values, preventing unintended sharing of mutable objects between different model configurations.

Sources: [hnet/models/config_hnet.py:1-32]()

---

# Page: Model Variants

# Model Variants

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [configs/hnet_1stage_L.json](configs/hnet_1stage_L.json)
- [configs/hnet_1stage_XL.json](configs/hnet_1stage_XL.json)
- [configs/hnet_2stage_L.json](configs/hnet_2stage_L.json)
- [configs/hnet_2stage_XL.json](configs/hnet_2stage_XL.json)
- [configs/hnet_2stage_XL_chinese.json](configs/hnet_2stage_XL_chinese.json)
- [configs/hnet_2stage_XL_code.json](configs/hnet_2stage_XL_code.json)

</details>



This document describes the different H-Net model variants available in the repository, their configurations, and architectural differences. These variants differ in size, hierarchical structure, and domain specialization.

For information about the configuration system and parameter details, see [Configuration Classes](#4.1). For details about the core architecture concepts, see [Architecture](#3).

## Overview

H-Net provides six distinct model variants organized along three dimensions:

- **Size**: Large (L) and Extra Large (XL) variants with different parameter counts.
- **Architecture**: 1-stage and 2-stage hierarchical structures.
- **Domain**: General purpose, Chinese language, and code generation specializations.

All variants share the same core architectural principles but differ in their specific configurations, layer counts, and dimensional parameters defined in the `configs/` directory.

## Model Variant Categories

### Size Variants

The H-Net models come in two primary sizes, primarily distinguished by the final stage dimensions:

| Variant | Model Dimensions (`d_model`) | Intermediate Dimensions (`d_intermediate`) |
|---------|------------------|------------------------|
| **L (Large)** | 1024 → 1536 [configs/hnet_1stage_L.json:3]() | 4096 [configs/hnet_1stage_L.json:4]() |
| **XL (Extra Large)** | 1024 → 2048 [configs/hnet_1stage_XL.json:3]() | 5504 [configs/hnet_1stage_XL.json:4]() |

### Architecture Variants

#### 1-Stage Architecture
Single-level hierarchical processing with simpler chunking structure. The layout consists of an isotropic preamble, a single recursive hierarchical block, and an isotropic postamble.
- **Architecture layout**: `["m4", ["Txx"], "m4"]` [configs/hnet_1stage_L.json:2]()
- **Model progression**: 2-level `d_model` array [configs/hnet_1stage_L.json:3]()

#### 2-Stage Architecture  
Multi-level hierarchical processing with nested chunking. These models wrap a second level of hierarchical processing within the first level's recursive block.
- **Architecture layout**: `["m4", ["T1m4", ["Txx"], "m4T1"], "m4"]` [configs/hnet_2stage_L.json:2]()
- **Model progression**: 3-level `d_model` array [configs/hnet_2stage_L.json:3]()

### Domain Specializations

While all models use a byte-level `vocab_size` of 256 [configs/hnet_1stage_L.json:5](), specific variants are tuned for different datasets via their `arch_layout` depth.

| Specialization | Configuration File | Depth (Inner Transformer) |
|---------------|---------------|-------------------------|
| **General (L)** | `hnet_1stage_L.json` | 22 Layers [configs/hnet_1stage_L.json:2]() |
| **General (XL)** | `hnet_1stage_XL.json` | 24 Layers [configs/hnet_1stage_XL.json:2]() |
| **Chinese** | `hnet_2stage_XL_chinese.json` | 30 Layers [configs/hnet_2stage_XL_chinese.json:2]() |
| **Code** | `hnet_2stage_XL_code.json` | 28 Layers [configs/hnet_2stage_XL_code.json:2]() |

Sources: [configs/hnet_1stage_L.json](), [configs/hnet_1stage_XL.json](), [configs/hnet_2stage_L.json](), [configs/hnet_2stage_XL.json](), [configs/hnet_2stage_XL_chinese.json](), [configs/hnet_2stage_XL_code.json]()

## Model Variant Hierarchy

This diagram maps the logical categories to the specific configuration files and the code entities that process them.

```mermaid
graph TD
    subgraph "H-Net Model Variants"
        ROOT["hnet model variants"]
        
        subgraph "Size Categories"
            L["L (Large)"]
            XL["XL (Extra Large)"]
        end
        
        subgraph "Architecture Types"
            STAGE1["1-stage"]
            STAGE2["2-stage"]
        end
    end
    
    subgraph "Config Files (configs/)"
        L1["hnet_1stage_L.json"]
        XL1["hnet_1stage_XL.json"]
        L2["hnet_2stage_L.json"]
        XL2["hnet_2stage_XL.json"]
        XL2_CN["hnet_2stage_XL_chinese.json"]
        XL2_CODE["hnet_2stage_XL_code.json"]
    end

    subgraph "Code Processing"
        HCFG["HNetConfig"]
        PARSER["arch_layout parser"]
    end
    
    ROOT --> L
    ROOT --> XL
    ROOT --> STAGE1
    ROOT --> STAGE2
    
    L --> L1
    L --> L2
    XL --> XL1
    XL --> XL2
    XL --> XL2_CN
    XL --> XL2_CODE
    
    STAGE1 --> L1
    STAGE1 --> XL1
    STAGE2 --> L2
    STAGE2 --> XL2
    STAGE2 --> XL2_CN
    STAGE2 --> XL2_CODE

    L1 & XL1 & L2 & XL2 & XL2_CN & XL2_CODE --> HCFG
    HCFG --> PARSER
```

Sources: [configs/hnet_1stage_L.json](), [configs/hnet_1stage_XL.json](), [configs/hnet_2stage_L.json](), [configs/hnet_2stage_XL.json](), [configs/hnet_2stage_XL_chinese.json](), [configs/hnet_2stage_XL_code.json]()

## Specific Model Variants

### hnet_1stage_L
Single-stage large model with streamlined hierarchical processing.
- `arch_layout`: `["m4", ["T22"], "m4"]` [configs/hnet_1stage_L.json:2]()
- `d_model`: `[1024, 1536]` [configs/hnet_1stage_L.json:3]()
- `d_intermediate`: `[0, 4096]` [configs/hnet_1stage_L.json:4]()
- `attn_cfg.rotary_emb_dim`: `[32, 48]` [configs/hnet_1stage_L.json:14]()

### hnet_1stage_XL
Single-stage extra-large model with enhanced capacity.
- `arch_layout`: `["m4", ["T24"], "m4"]` [configs/hnet_1stage_XL.json:2]()
- `d_model`: `[1024, 2048]` [configs/hnet_1stage_XL.json:3]()
- `d_intermediate`: `[0, 5504]` [configs/hnet_1stage_XL.json:4]()
- `attn_cfg.rotary_emb_dim`: `[32, 64]` [configs/hnet_1stage_XL.json:14]()

### hnet_2stage_L
Two-stage large model with nested hierarchical processing.
- `arch_layout`: `["m4", ["T1m4", ["T26"], "m4T1"], "m4"]` [configs/hnet_2stage_L.json:2]()
- `d_model`: `[1024, 1024, 1536]` [configs/hnet_2stage_L.json:3]()
- `d_intermediate`: `[0, 2816, 4096]` [configs/hnet_2stage_L.json:4]()
- `attn_cfg.rotary_emb_dim`: `[32, 32, 48]` [configs/hnet_2stage_L.json:14]()

### hnet_2stage_XL
Two-stage extra-large model with maximum hierarchical complexity.
- `arch_layout`: `["m4", ["T1m4", ["T27"], "m4T1"], "m4"]` [configs/hnet_2stage_XL.json:2]()
- `d_model`: `[1024, 1536, 2048]` [configs/hnet_2stage_XL.json:3]()
- `d_intermediate`: `[0, 4096, 5504]` [configs/hnet_2stage_XL.json:4]()
- `attn_cfg.rotary_emb_dim`: `[32, 48, 64]` [configs/hnet_2stage_XL.json:14]()

### hnet_2stage_XL_chinese
Chinese language specialized variant of the 2-stage XL model.
- `arch_layout`: `["m4", ["T1m4", ["T30"], "m4T1"], "m4"]` [configs/hnet_2stage_XL_chinese.json:2]()
- `d_model`: `[1024, 1536, 2048]` [configs/hnet_2stage_XL_chinese.json:3]()

### hnet_2stage_XL_code
Code generation specialized variant of the 2-stage XL model.
- `arch_layout`: `["m4", ["T1m4", ["T28"], "m4T1"], "m4"]` [configs/hnet_2stage_XL_code.json:2]()
- `d_model`: `[1024, 1536, 2048]` [configs/hnet_2stage_XL_code.json:3]()

Sources: [configs/hnet_1stage_L.json](), [configs/hnet_1stage_XL.json](), [configs/hnet_2stage_L.json](), [configs/hnet_2stage_XL.json](), [configs/hnet_2stage_XL_chinese.json](), [configs/hnet_2stage_XL_code.json]()

## Configuration Data Flow

The following diagram illustrates how the JSON configurations are ingested by the system and translated into the `HNet` architecture.

```mermaid
graph LR
    subgraph "JSON Config"
        JSON["hnet_*.json"]
        AL["arch_layout"]
        DM["d_model"]
        AC["attn_cfg"]
    end
    
    subgraph "hnet.models.config"
        HNC["HNetConfig"]
        ATC["AttnConfig"]
        SMC["SSMConfig"]
    end
    
    subgraph "hnet.models.hnet"
        HNET["HNet"]
        STAGE["Stage Configuration"]
    end

    JSON --> HNC
    AL --> HNC
    DM --> HNC
    AC --> ATC
    HNC --> HNET
    HNET --> STAGE
```

Sources: [configs/hnet_1stage_L.json](), [configs/hnet_1stage_XL.json](), [configs/hnet_2stage_L.json](), [configs/hnet_2stage_XL.json](), [configs/hnet_2stage_XL_chinese.json](), [configs/hnet_2stage_XL_code.json]()

## Shared Configuration Parameters

All model variants share several consistent configuration parameters for the State Space Model (SSM) and Attention components:

### Common SSM Parameters (`ssm_cfg`)
- `chunk_size`: 256 [configs/hnet_1stage_L.json:7]()
- `d_conv`: 4 [configs/hnet_1stage_L.json:8]()
- `d_state`: 128 [configs/hnet_1stage_L.json:9]()
- `expand`: 2 [configs/hnet_1stage_L.json:10]()

### Variable Parameters by Size
| Parameter | L Variants | XL Variants |
|-----------|------------|-------------|
| `d_model` (Final) | 1536 [configs/hnet_1stage_L.json:3]() | 2048 [configs/hnet_1stage_XL.json:3]() |
| `d_intermediate` (Final) | 4096 [configs/hnet_1stage_L.json:4]() | 5504 [configs/hnet_1stage_XL.json:4]() |
| `rotary_emb_dim` (Final) | 48 [configs/hnet_1stage_L.json:14]() | 64 [configs/hnet_1stage_XL.json:14]() |

### Variable Parameters by Architecture
| Parameter | 1-Stage | 2-Stage |
|-----------|---------|---------|
| `d_model` depth | 2 stages [configs/hnet_1stage_L.json:3]() | 3 stages [configs/hnet_2stage_L.json:3]() |
| `window_size` | `[1023, -1]` [configs/hnet_1stage_L.json:15]() | `[1023, 1023, -1]` [configs/hnet_2stage_L.json:15]() |

Sources: [configs/hnet_1stage_L.json](), [configs/hnet_1stage_XL.json](), [configs/hnet_2stage_L.json](), [configs/hnet_2stage_XL.json](), [configs/hnet_2stage_XL_chinese.json](), [configs/hnet_2stage_XL_code.json]()

## Architecture Layout Patterns

The `arch_layout` parameter defines the hierarchical structure using a domain-specific language parsed during model initialization:

### Component Definitions
- `m4`: Mamba4 blocks used in isotropic stages (preamble/postamble) [configs/hnet_1stage_L.json:2]().
- `T##`: Transformer blocks where `##` indicates the number of layers (e.g., `T22`, `T27`) [configs/hnet_1stage_L.json:2]().
- `T1m4`: Transformer layer followed by Mamba4 block, often used at the start of a hierarchical stage [configs/hnet_2stage_L.json:2]().
- `m4T1`: Mamba4 block followed by Transformer layer, often used at the end of a hierarchical stage [configs/hnet_2stage_L.json:2]().
- **Nested Arrays**: Define recursive hierarchical stages. The first and last elements of the outer list are the preamble and postamble, while the middle element (an array) defines the recursive step [configs/hnet_1stage_L.json:2]().

Sources: [configs/hnet_1stage_L.json](), [configs/hnet_1stage_XL.json](), [configs/hnet_2stage_L.json](), [configs/hnet_2stage_XL.json](), [configs/hnet_2stage_XL_chinese.json](), [configs/hnet_2stage_XL_code.json]()

---

# Page: Core Modules

# Core Modules

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [hnet/modules/__init__.py](hnet/modules/__init__.py)
- [hnet/modules/block.py](hnet/modules/block.py)

</details>



This page provides an overview of the modular building blocks that comprise H-Net's architecture. The core modules are located in the `hnet/modules/` directory and implement the fundamental components used throughout the H-Net system, including attention mechanisms, feed-forward networks, building blocks, and utility functions.

For detailed information about specific module types, see [Attention Mechanisms](#5.1), [Feed-Forward Networks](#5.2), [Building Blocks](#5.3), and [Utilities](#5.4). For the higher-level H-Net architecture that uses these modules, see [Architecture](#3).

## Module Organization

The H-Net modules are organized into a cohesive package structure that exports the essential building blocks used by the main H-Net model. The module exports are defined in the package's `__init__.py` file.

### Exported Components

| Component | Module | Purpose |
|-----------|--------|---------|
| `Block` | `block.py` | Fundamental building block combining mixer and MLP components |
| `CausalMHA` | `mha.py` | Causal multi-head attention implementation |
| `SwiGLU` | `mlp.py` | SwiGLU activation function for feed-forward networks |
| `get_seq_idx` | `utils.py` | Utility function for sequence indexing |

Sources: [hnet/modules/__init__.py:1-4]()

## Block Factory System

The core module architecture centers around a flexible block factory system that creates configurable processing units. The `create_block` function serves as the primary factory for instantiating different types of blocks based on architectural specifications.

### Block Architecture Types

```mermaid
graph TD
    create_block["create_block()"] --> arch_decision{"arch character"}
    
    arch_decision -->|"t"| CausalMHA_only["CausalMHA + Identity"]
    arch_decision -->|"T"| CausalMHA_full["CausalMHA + SwiGLU"]
    arch_decision -->|"m"| Mamba2_only["Mamba2Wrapper + Identity"]
    arch_decision -->|"M"| Mamba2_full["Mamba2Wrapper + SwiGLU"]
    
    CausalMHA_only --> Block_t["Block"]
    CausalMHA_full --> Block_T["Block"]
    Mamba2_only --> Block_m["Block"]
    Mamba2_full --> Block_M["Block"]
    
    Block_t --> RMSNorm["RMSNorm"]
    Block_T --> RMSNorm
    Block_m --> RMSNorm
    Block_M --> RMSNorm
```

Sources: [hnet/modules/block.py:35-83]()

### Component Selection Logic

The factory uses a character-based encoding system to determine component selection:

- **Mixer Selection**: `"t"/"T"` for transformer-style attention (`CausalMHA`), `"m"/"M"` for state space models (`Mamba2Wrapper`) [hnet/modules/block.py:50-57]().
- **MLP Selection**: Uppercase letters (`"T"`, `"M"`) include MLP components (`SwiGLU`), lowercase letters (`"t"`, `"m"`) use `nn.Identity` [hnet/modules/block.py:62-69]().
- **Normalization**: All blocks use `RMSNorm` from `flash_attn.ops.triton.layer_norm` with configurable `norm_epsilon` [hnet/modules/block.py:74-82]().

Sources: [hnet/modules/block.py:50-83]()

## Block Implementation

The `Block` class provides a standardized interface for combining mixer and MLP components with proper normalization and residual connections.

### Block Structure

```mermaid
graph LR
    input["hidden_states"] --> norm1["RMSNorm (norm1)"]
    norm1 --> mixer["mixer (CausalMHA/Mamba2Wrapper)"]
    mixer --> norm2["RMSNorm (norm2, optional)"]
    norm2 --> mlp["mlp (SwiGLU, optional)"]
    mlp --> output["Output Tensor"]
    
    input -.-> residual1["residual"]
    residual1 -.-> norm1
    mixer -.-> residual2["residual"]
    residual2 -.-> norm2
```

Sources: [hnet/modules/block.py:86-137]()

### Key Features

- **Pre-normalization**: Uses `RMSNorm` before mixer and MLP components via `prenorm=True` [hnet/modules/block.py:115-120]().
- **Residual Connections**: Supports optional residual connections in FP32 to maintain precision [hnet/modules/block.py:96-119]().
- **Conditional MLP**: The `self.mlp` and `self.norm2` layers are only instantiated if `mlp_cls` is not `nn.Identity` [hnet/modules/block.py:99-103]().
- **Inference Support**: Provides specialized `step()` method for autoregressive inference, managing KV caches and SSM states [hnet/modules/block.py:144-161]().

Sources: [hnet/modules/block.py:86-161]()

## State Space Model Integration

The `Mamba2Wrapper` class provides a unified interface for state space models that matches the attention mechanism interface used in H-Net.

### Mamba2Wrapper State Management

```mermaid
graph TB
    subgraph "Mamba2Wrapper.step()"
        inference_params["inference_params"]
        key_value_memory["key_value_memory_dict"]
    end
    
    subgraph "hnet/modules/block.py"
        conv_state["conv_state"]
        ssm_state["ssm_state"]
    end
    
    inference_params --> key_value_memory
    key_value_memory -->|"layer_idx"| conv_state
    key_value_memory -->|"layer_idx"| ssm_state
    
    conv_state -->|"super().step()"| update_conv["Update conv_state"]
    ssm_state -->|"super().step()"| update_ssm["Update ssm_state"]
    
    update_conv -->|"copy_"| key_value_memory
    update_ssm -->|"copy_"| key_value_memory
```

Sources: [hnet/modules/block.py:15-33]()

## Module Dependencies

The core modules have carefully managed dependencies to ensure efficient operation and maintain compatibility with high-performance kernels.

### Dependency Graph

```mermaid
graph TD
    subgraph "External"
        torch["torch.nn"]
        flash_attn["flash_attn.ops.triton.layer_norm"]
        mamba_ssm["mamba_ssm.modules.mamba2"]
    end
    
    subgraph "hnet/modules/"
        block_py["block.py"]
        mha_py["mha.py"]
        mlp_py["mlp.py"]
    end
    
    torch --> block_py
    flash_attn -->|"RMSNorm"| block_py
    mamba_ssm -->|"Mamba2"| block_py
    
    mha_py -->|"CausalMHA"| block_py
    mlp_py -->|"SwiGLU"| block_py
    
    block_py -->|"Block"| hnet_models["hnet/models/"]
```

Sources: [hnet/modules/block.py:1-13]()

## Module Integration Pattern

The core modules follow a consistent integration pattern that enables flexible composition while maintaining performance.

### Factory Pattern Implementation

The `create_block` function demonstrates the factory pattern used throughout H-Net's module system:

1. **Configuration-driven instantiation**: Components are created based on string-encoded architecture specifications (`t`, `T`, `m`, `M`) [hnet/modules/block.py:50-71]().
2. **Partial application**: Uses `functools.partial` to pre-configure components with common `factory_kwargs` (device, dtype) [hnet/modules/block.py:47-74]().
3. **Unified interfaces**: Both `CausalMHA` and `Mamba2Wrapper` expose `step()` and `forward()` methods with compatible signatures [hnet/modules/block.py:20-32]().
4. **Cache Management**: The `Block` class delegates inference cache allocation to the underlying mixer via `allocate_inference_cache` [hnet/modules/block.py:139-142]().

Sources: [hnet/modules/block.py:35-161]()

This modular design enables H-Net to support different architectural configurations (e.g., hybrid Transformer-SSM models) while maintaining code reusability and ensuring consistent behavior across component types.

---

# Page: Attention Mechanisms

# Attention Mechanisms

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [hnet/modules/mha.py](hnet/modules/mha.py)
- [hnet/modules/rotary.py](hnet/modules/rotary.py)

</details>



This document covers the attention mechanism implementations in H-Net, including multi-head attention, FlashAttention integration, and rotary positional embeddings. These components provide the contextual relationship modeling capabilities within H-Net's hierarchical architecture.

For information about feed-forward networks that complement attention mechanisms, see [Feed-Forward Networks](5.2). For the overall building block system that orchestrates attention and other components, see [Building Blocks](5.3).

## Overview of Attention Components

H-Net implements optimized attention mechanisms through several key classes that work together to provide efficient sequence modeling capabilities.

```mermaid
graph TB
    subgraph "Attention Module Architecture"
        CausalMHA["CausalMHA [hnet/modules/mha.py]"]
        FlashSelfAttn["FlashCausalSelfAttention [hnet/modules/mha.py]"]
        FlashCrossAttn["FlashCausalCrossAttention [hnet/modules/mha.py]"]
        RotaryEmb["RotaryEmbedding [hnet/modules/rotary.py]"]
        LinearRes["LinearResidual [hnet/modules/mha.py]"]
    end
    
    subgraph "External Dependencies"
        FlashAttnLib["flash_attn library"]
        TorchNN["torch.nn"]
    end
    
    subgraph "Data Flow"
        Input["Input Tensor (B, L, D)"]
        QKV["Wqkv Linear Layer [hnet/modules/mha.py:222]"]
        RotaryApply["apply_rotary_emb_qkv_ [hnet/modules/rotary.py:141]"]
        AttentionComp["FlashAttention Kernels"]
        Output["out_proj Linear Layer [hnet/modules/mha.py:237]"]
    end
    
    CausalMHA --> FlashSelfAttn
    CausalMHA --> FlashCrossAttn
    CausalMHA --> RotaryEmb
    CausalMHA --> LinearRes
    
    FlashSelfAttn --> FlashAttnLib
    FlashCrossAttn --> FlashAttnLib
    
    Input --> QKV
    QKV --> RotaryApply
    RotaryApply --> AttentionComp
    AttentionComp --> Output
    
    CausalMHA --> QKV
    RotaryEmb --> RotaryApply
    FlashSelfAttn --> AttentionComp
    FlashCrossAttn --> AttentionComp
```

**Sources:** [hnet/modules/mha.py:18-404](), [hnet/modules/rotary.py:1-684]()

## CausalMHA - Main Attention Interface

The `CausalMHA` class [hnet/modules/mha.py:191]() serves as the primary attention interface in H-Net, providing a unified API for both self-attention and cross-attention operations with integrated rotary positional embeddings.

| Component | Purpose | Configuration |
|-----------|---------|---------------|
| `Wqkv` | QKV projection layer | `nn.Linear(d_model, qkv_dim)` [hnet/modules/mha.py:222]() |
| `inner_attn` | Self-attention computation | `FlashCausalSelfAttention` [hnet/modules/mha.py:239]() |
| `inner_cross_attn` | Cross-attention computation | `FlashCausalCrossAttention` [hnet/modules/mha.py:241]() |
| `out_proj` | Output projection | `nn.Linear(d_model, d_model)` [hnet/modules/mha.py:237]() |
| `rotary_emb` | Positional encoding | `RotaryEmbedding` [hnet/modules/mha.py:244]() |

```mermaid
graph LR
    subgraph "CausalMHA Forward Pass"
        Input["x (B, L, D)"]
        QKVProj["Wqkv Projection [hnet/modules/mha.py:338]"]
        QKVReshape["rearrange [hnet/modules/mha.py:339]"]
        RotaryOp["apply_rotary_emb_qkv_ [hnet/modules/mha.py:343]"]
        AttentionSplit{"Inference Params?"}
        SelfAttn["inner_attn [hnet/modules/mha.py:348]"]
        CrossAttn["flash_attn_with_kvcache [hnet/modules/mha.py:365]"]
        OutProj["out_proj [hnet/modules/mha.py:400]"]
        Output["Output (B, L, D)"]
    end
    
    Input --> QKVProj
    QKVProj --> QKVReshape
    QKVReshape --> RotaryOp
    RotaryOp --> AttentionSplit
    AttentionSplit -->|"None (Training)"| SelfAttn
    AttentionSplit -->|"Present (Inference)"| CrossAttn
    SelfAttn --> OutProj
    CrossAttn --> OutProj
    OutProj --> Output
```

**Sources:** [hnet/modules/mha.py:191-244](), [hnet/modules/mha.py:336-401]()

## FlashAttention Integration

H-Net integrates FlashAttention for memory-efficient attention computation, supporting both self-attention and cross-attention patterns with variable-length sequences.

### FlashCausalSelfAttention

The `FlashCausalSelfAttention` class [hnet/modules/mha.py:18]() implements causal self-attention using FlashAttention kernels. It supports both standard batched tensors and packed "varlen" sequences via `cu_seqlens` [hnet/modules/mha.py:57]().

*   **Training/Standard Path**: Uses `flash_attn_qkvpacked_func` [hnet/modules/mha.py:70]().
*   **Variable Length Path**: Uses `flash_attn_varlen_qkvpacked_func` [hnet/modules/mha.py:61]().

**Sources:** [hnet/modules/mha.py:18-75]()

### FlashCausalCrossAttention

The `FlashCausalCrossAttention` class [hnet/modules/mha.py:78]() implements causal cross-attention. This is primarily used for key-value caching scenarios where the query sequence length differs from the key/value sequence length [hnet/modules/mha.py:113-114]().

**Sources:** [hnet/modules/mha.py:78-152]()

## Rotary Positional Embeddings

The `RotaryEmbedding` class [hnet/modules/rotary.py:375]() implements RoFormer-style rotary positional embeddings. It calculates cosine and sine tables and applies them to the query and key projections.

### RotaryEmbedding Configuration

| Parameter | Purpose | Source |
|-----------|---------|---------|
| `dim` | Rotary embedding dimension | [hnet/modules/rotary.py:382]() |
| `base` | Frequency base (default 10000) | [hnet/modules/rotary.py:383]() |
| `interleaved` | GPT-J style rotation if True | [hnet/modules/rotary.py:384]() |
| `scale_base` | XPos scaling base | [hnet/modules/rotary.py:385]() |

The application of these embeddings is typically handled by `apply_rotary_emb_qkv_` [hnet/modules/rotary.py:141](), which performs an in-place rotation on the QKV tensor to minimize memory overhead.

**Sources:** [hnet/modules/rotary.py:375-590](), [hnet/modules/rotary.py:141-205]()

## Key-Value Caching

H-Net implements efficient KV caching for inference through the `_update_kv_cache` function [hnet/modules/mha.py:162]() and specialized attention paths using `flash_attn_with_kvcache` [hnet/modules/mha.py:365]().

### KV Cache Management

```mermaid
graph LR
    subgraph "KV Cache System"
        InferenceParams["inference_params [hnet/modules/mha.py:365]"]
        KVCache["key_value_memory_dict [hnet/modules/mha.py:166]"]
        CacheUpdate["_update_kv_cache [hnet/modules/mha.py:162]"]
        AttentionWithCache["flash_attn_with_kvcache [hnet/modules/mha.py:12]"]
    end
    
    subgraph "Cache Flow"
        NewKV["New KV (B, L_new, 2, H, D)"]
        CachedKV["Cached KV (B, L_total, 2, H, D)"]
        Query["Query (B, L_new, H, D)"]
    end
    
    InferenceParams --> KVCache
    KVCache --> CacheUpdate
    NewKV --> CacheUpdate
    CacheUpdate --> CachedKV
    Query --> AttentionWithCache
    CachedKV --> AttentionWithCache
```

The cache is pre-allocated based on `max_batch_size` and `max_seqlen` stored in `inference_params` [hnet/modules/mha.py:168-169](). During each generation step, the new key-value pairs are written into the pre-allocated buffer at the appropriate `seqlen_offset` [hnet/modules/mha.py:182-187]().

**Sources:** [hnet/modules/mha.py:162-189](), [hnet/modules/mha.py:365-385]()

## Integration with H-Net Architecture

Attention mechanisms are integrated into H-Net's hierarchical processing through the building block system. The `CausalMHA` module is instantiated within blocks when the architecture layout specifies attention layers.

### Attention Configuration

The `AttnConfig` dataclass (referenced in `CausalMHA.__init__`) defines the parameters for the attention mechanism, including:
*   `num_heads`: Number of query heads [hnet/modules/mha.py:202]().
*   `num_heads_kv`: Number of key/value heads for Grouped Query Attention (GQA) [hnet/modules/mha.py:203]().
*   `window_size`: Sliding window size for local attention [hnet/modules/mha.py:214]().

**Sources:** [hnet/modules/mha.py:191-244]()

---

# Page: Feed-Forward Networks

# Feed-Forward Networks

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [hnet/modules/block.py](hnet/modules/block.py)
- [hnet/modules/mlp.py](hnet/modules/mlp.py)

</details>



This document covers the feed-forward network components used in H-Net's architecture, specifically the `SwiGLU` implementation and related MLP components. These modules provide the non-linear transformations that complement the attention mechanisms and state space models in H-Net's hierarchical processing pipeline.

For attention mechanisms, see [5.1 Attention Mechanisms](). For information about how feed-forward networks integrate with other components in building blocks, see [5.3 Building Blocks]().

## SwiGLU Architecture

The primary feed-forward network component in H-Net is the `SwiGLU` class, which implements a gated linear unit architecture with SwiGLU activation. This design is based on the Mamba state-space model implementation and provides efficient non-linear transformations for sequence modeling.

**SwiGLU Component Architecture**

```mermaid
graph TD
    Input["Input Tensor<br/>Shape: (B, L, d_model)"]
    
    subgraph SwiGLU_Module["SwiGLU (hnet/modules/mlp.py)"]
        FC1["fc1: nn.Linear<br/>d_model → 2×d_intermediate"]
        CHUNK["torch.chunk(2, dim=-1)"]
        GATE["Gate Component<br/>Shape: (B, L, d_intermediate)"]
        VALUE["Value Component<br/>Shape: (B, L, d_intermediate)"]
        SWIGLU_ACT["swiglu(gate, y)<br/>(flash_attn.ops.activations)"]
        FC2["fc2: nn.Linear<br/>d_intermediate → d_model"]
    end
    
    Output["Output Tensor<br/>Shape: (B, L, d_model)"]
    
    Input --> FC1
    FC1 --> CHUNK
    CHUNK --> GATE
    CHUNK --> VALUE
    GATE --> SWIGLU_ACT
    VALUE --> SWIGLU_ACT
    SWIGLU_ACT --> FC2
    FC2 --> Output
```

Sources: [hnet/modules/mlp.py:9-33]()

## Implementation Details

The `SwiGLU` class provides several key features for efficient feed-forward processing:

### Dimension Calculation

The intermediate dimension is automatically calculated using a specific formula to optimize performance if not explicitly provided:

| Parameter | Default Value | Description |
|-----------|---------------|-------------|
| `d_intermediate` | `int(8 * d_model / 3)` | Intermediate layer width [hnet/modules/mlp.py:21-23]() |
| `multiple_of` | `128` | Alignment constraint for tensor operations [hnet/modules/mlp.py:15]() |
| `bias` | `False` | Whether to include bias terms [hnet/modules/mlp.py:14]() |

The dimension calculation ensures optimal memory alignment by rounding to multiples of 128, which improves computational efficiency on modern hardware.

Sources: [hnet/modules/mlp.py:21-24]()

### Linear Transformations

The module uses two linear layers with specific configurations:

**Linear Layer Configuration**

```mermaid
graph LR
    subgraph FC1_Layer["self.fc1 (nn.Linear)"]
        INPUT_FC1["Input: d_model"]
        OUTPUT_FC1["Output: 2×d_intermediate"]
    end
    
    subgraph FC2_Layer["self.fc2 (nn.Linear)"]
        INPUT_FC2["Input: d_intermediate"]
        OUTPUT_FC2["Output: d_model"]
    end
    
    INPUT_FC1 --> OUTPUT_FC1
    OUTPUT_FC1 --> SPLIT["y.chunk(2, dim=-1)"]
    SPLIT --> SWIGLU_OP["swiglu(gate, y)"]
    SWIGLU_OP --> INPUT_FC2
    INPUT_FC2 --> OUTPUT_FC2
```

Sources: [hnet/modules/mlp.py:25-26]()

### Activation Function

The SwiGLU activation is implemented using the optimized `swiglu` function from `flash_attn.ops.activations`:

```python
# Forward pass implementation in hnet/modules/mlp.py
def forward(self, x):
    y = self.fc1(x)                # Project to 2×d_intermediate
    y, gate = y.chunk(2, dim=-1)   # Split into gate and value
    y = swiglu(gate, y)            # Apply gated activation
    y = self.fc2(y)                # Project back to d_model
    return y
```

The `swiglu` function applies the mathematical operation: `swiglu(gate, value) = silu(gate) * value`, where `silu` is the Sigmoid Linear Unit activation.

Sources: [hnet/modules/mlp.py:6](), [hnet/modules/mlp.py:28-33]()

## Integration with H-Net Architecture

The `SwiGLU` module is integrated into the H-Net architecture via the `create_block` factory function. The activation of the MLP component depends on the architecture string provided to the factory.

**Block-Level MLP Integration**

| Architecture Code | Mixer Component | MLP Component |
|-------------------|-----------------|---------------|
| `T` | `CausalMHA` | `SwiGLU` |
| `M` | `Mamba2Wrapper` | `SwiGLU` |
| `t` | `CausalMHA` | `nn.Identity` |
| `m` | `Mamba2Wrapper` | `nn.Identity` |

Sources: [hnet/modules/block.py:50-71]()

**MLP Data Flow in Block**

```mermaid
graph TD
    subgraph Block_Module["Block (hnet/modules/block.py)"]
        NORM1["self.norm1 (RMSNorm)"]
        MIXER["self.mixer (CausalMHA/Mamba2Wrapper)"]
        NORM2["self.norm2 (RMSNorm)"]
        MLP["self.mlp (SwiGLU)"]
        RES1["Residual Addition"]
        RES2["Residual Addition"]
    end

    INPUT["hidden_states"] --> NORM1
    NORM1 --> MIXER
    MIXER --> RES1
    RES1 --> NORM2
    NORM2 --> MLP
    MLP --> RES2
    RES2 --> OUTPUT["output_states"]
```

Sources: [hnet/modules/block.py:108-137]()

## Technical Specifications

### Constructor Parameters

The `SwiGLU` constructor (`hnet/modules/mlp.py:10-18`) accepts the following parameters:

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `d_model` | `int` | Required | Input/output dimension |
| `d_intermediate` | `int` | `None` | Intermediate layer dimension |
| `bias` | `bool` | `False` | Whether to use bias in linear layers |
| `multiple_of` | `int` | `128` | Alignment constraint for dimensions |
| `device` | `torch.device` | `None` | Device for tensor allocation |
| `dtype` | `torch.dtype` | `None` | Data type for parameters |

### Memory and Performance Considerations

The implementation includes several optimizations:

1. **Dimension Alignment**: Intermediate dimensions are rounded to multiples of 128 for optimal memory access patterns [hnet/modules/mlp.py:24]().
2. **Bias Elimination**: Default configuration excludes bias terms to reduce parameter count [hnet/modules/mlp.py:14]().
3. **FlashAttention Integration**: Uses optimized `swiglu` implementation from `flash_attn` for better performance [hnet/modules/mlp.py:6]().
4. **Chunking Operation**: Efficient tensor splitting via `y.chunk(2, dim=-1)` [hnet/modules/mlp.py:30]().

Sources: [hnet/modules/mlp.py:1-34]()

---

# Page: Building Blocks

# Building Blocks

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [hnet/modules/block.py](hnet/modules/block.py)
- [hnet/modules/isotropic.py](hnet/modules/isotropic.py)

</details>



This page documents the modular building blocks that form the foundation of H-Net's architecture. It covers the block factory system used to create different types of processing units and the `Isotropic` components that handle non-hierarchical sequence processing.

For hierarchical processing components like Dynamic Chunking, see [Dynamic Chunking](#3.3). For specific attention and feed-forward implementations, see [Attention Mechanisms](#5.1) and [Feed-Forward Networks](#5.2).

## Block Factory System

The block factory system provides a unified interface for creating different types of processing blocks based on architecture specifications. The `create_block` function [hnet/modules/block.py:35-46]() serves as the central factory that instantiates blocks with different mixers (attention or state space models) and optional MLP components.

### Architecture Types

The factory supports four primary architecture types, encoded as single characters in the `arch` parameter [hnet/modules/block.py:36]():

| Architecture | Mixer Type | MLP | Description |
|-------------|------------|-----|-------------|
| `"t"` | `CausalMHA` | `nn.Identity` | Transformer block with attention only |
| `"T"` | `CausalMHA` | `SwiGLU` | Transformer block with attention and MLP |
| `"m"` | `Mamba2Wrapper` | `nn.Identity` | Mamba block with SSM only |
| `"M"` | `Mamba2Wrapper` | `SwiGLU` | Mamba block with SSM and MLP |

### Block Factory Flow

```mermaid
graph TD
    create_block["create_block()"] --> arch_check{"arch Type"}
    
    arch_check -->|"t" or "T"| attn_mixer["CausalMHA Mixer"]
    arch_check -->|"m" or "M"| ssm_mixer["Mamba2Wrapper Mixer"]
    
    attn_mixer --> mlp_check1{"Include MLP?"}
    ssm_mixer --> mlp_check2{"Include MLP?"}
    
    mlp_check1 -->|"T"| swiglu1["SwiGLU MLP"]
    mlp_check1 -->|"t"| identity1["nn.Identity"]
    mlp_check2 -->|"M"| swiglu2["SwiGLU MLP"]
    mlp_check2 -->|"m"| identity2["nn.Identity"]
    
    swiglu1 --> norm1["RMSNorm"]
    identity1 --> norm1
    swiglu2 --> norm2["RMSNorm"]
    identity2 --> norm2
    
    norm1 --> block1["Block Instance"]
    norm2 --> block2["Block Instance"]
```

**Sources:** [hnet/modules/block.py:35-83]()

## Core Block Architecture

The `Block` class [hnet/modules/block.py:86-94]() implements the fundamental processing unit used throughout H-Net. Each block follows a consistent structure with pre-normalization, mixer processing, and optional MLP processing.

### Block Structure

```mermaid
graph TB
    input["hidden_states"] --> norm1["RMSNorm (norm1)"]
    norm1 --> mixer["mixer (CausalMHA/Mamba2Wrapper)"]
    mixer --> norm2_check{"Has mlp?"}
    
    norm2_check -->|Yes| norm2["RMSNorm (norm2)"]
    norm2_check -->|No| output["Output hidden_states"]
    norm2 --> mlp["mlp (SwiGLU)"]
    mlp --> output
    
    input -.-> residual["residual (Residual Stream)"]
    residual -.-> norm1
    mixer -.-> residual
    norm2 -.-> residual
    mlp -.-> residual
```

### Block Components

The `Block` class contains these key components:

- **norm1**: `RMSNorm` for pre-normalization before the mixer [hnet/modules/block.py:97]().
- **mixer**: Either `CausalMHA` or `Mamba2Wrapper` for sequence processing [hnet/modules/block.py:98]().
- **norm2**: Optional `RMSNorm` for pre-normalization before the MLP [hnet/modules/block.py:100]().
- **mlp**: Optional `SwiGLU` feed-forward network or `nn.Identity` [hnet/modules/block.py:101-103]().

The block supports both training and inference modes, with special handling for inference caching via `allocate_inference_cache` [hnet/modules/block.py:139-142]() and step-by-step generation via `step` [hnet/modules/block.py:144-161]().

**Sources:** [hnet/modules/block.py:86-162]()

## Mamba2Wrapper

The `Mamba2Wrapper` class [hnet/modules/block.py:15-32]() adapts the `Mamba2` state space model from `mamba_ssm` to work with H-Net's inference interface. It provides the same `step` method interface as the attention components for consistent generation.

### Mamba2Wrapper Interface

```mermaid
graph LR
    mamba2["Mamba2 (mamba_ssm)"] --> wrapper["Mamba2Wrapper"]
    wrapper --> step_method["step()"]
    wrapper --> cache_mgmt["inference_params Management"]
    
    step_method --> conv_state["conv_state"]
    step_method --> ssm_state["ssm_state"]
    
    cache_mgmt --> update["In-place copy_()"]
    update --> conv_state
    update --> ssm_state
```

The wrapper manages state caching by retrieving and updating the `conv_state` and `ssm_state` within the `inference_params.key_value_memory_dict` using the block's `layer_idx` [hnet/modules/block.py:22-31]().

**Sources:** [hnet/modules/block.py:15-33]()

## Isotropic Components

The `Isotropic` class [hnet/modules/isotropic.py:45-53]() handles non-hierarchical processing by stacking multiple blocks in sequence. Unlike the hierarchical components that use dynamic chunking, isotropic processing treats all sequence positions uniformly within its stage.

### Isotropic Architecture

```mermaid
graph TB
    config["HNetConfig"] --> arch_layout["arch_layout"]
    arch_layout --> parse["re.findall(r'([mMtT])(\d+)', arch_layout)"]
    parse --> create_layers["create_block() factory loop"]
    
    create_layers --> block1["Block 1"]
    create_layers --> block2["Block 2"]
    create_layers --> blockn["Block N"]
    
    block1 --> block2
    block2 --> blockn
    blockn --> rmsnorm["Final RMSNorm"]
    
    subgraph "Layer Heterogeneity"
        block1 -.-> mixer1["Mixer: SSM or Attention"]
        block2 -.-> mixer2["Mixer: SSM or Attention"]
        blockn -.-> mixern["Mixer: SSM or Attention"]
    end
```

### Architecture Layout Parsing

The `Isotropic` class parses architecture layouts using regular expressions to extract block specifications from `config.arch_layout` [hnet/modules/isotropic.py:62-66](). The layout format is `[mMtT]\d+`, where:

- The letter specifies the architecture type (`m`, `M`, `t`, `T`) as defined in the factory system.
- The number specifies how many consecutive blocks of that type to create [hnet/modules/isotropic.py:74-88]().

For example, `"m4T2"` creates 4 Mamba blocks followed by 2 Transformer blocks with MLPs.

**Sources:** [hnet/modules/isotropic.py:45-98]()

## Inference Parameters

The `IsotropicInferenceParams` dataclass [hnet/modules/isotropic.py:20-30]() manages state during inference, particularly for key-value caching and sequence tracking.

### Inference State Management

```mermaid
graph TB
    params["IsotropicInferenceParams"] --> kv_dict["key_value_memory_dict"]
    params --> seqlen["max_seqlen"]
    params --> batch["max_batch_size"]
    params --> offset["seqlen_offset"]
    
    kv_dict --> layer0["Layer 0 Cache (dict index)"]
    kv_dict --> layer1["Layer 1 Cache (dict index)"]
    
    layer0 --> ssm_cache["Mamba Cache: (conv_state, ssm_state)"]
    layer1 --> attn_cache["Attention Cache: (K, V)"]
```

The inference parameters support both packed and unpacked sequence formats, with `seqlen_offset` tracking the cumulative length during generation [hnet/modules/isotropic.py:185-186, 202]().

**Sources:** [hnet/modules/isotropic.py:20-43, 100-120]()

## Processing Flow

The `Isotropic` forward pass handles different mixer types dynamically, adjusting tensor dimensions and mixer arguments (like `cu_seqlens` for attention or `seq_idx` for SSM) based on whether the data is in packed or unpacked format [hnet/modules/isotropic.py:135-150]().

### Dynamic Processing

```mermaid
graph TD
    input["hidden_states"] --> check_format{"packed (bool)?"}
    check_format -->|True| packed_flow["Packed (cu_seqlens, max_seqlen)"]
    check_format -->|False| unpacked_flow["Unpacked (B, L, D)"]
    
    packed_flow --> layer_loop["for layer, arch in zip(self.layers, self.arch_full)"]
    unpacked_flow --> layer_loop
    
    layer_loop --> arch_check{"arch Type"}
    arch_check -->|"m" or "M"| ssm_process["SSM mixer_kwargs"]
    arch_check -->|"t" or "T"| attn_process["Attention mixer_kwargs"]
    
    ssm_process --> block_forward["layer(hidden_states, residual, ...)"]
    attn_process --> block_forward
    
    block_forward --> next_layer{"More Layers?"}
    next_layer -->|Yes| layer_loop
    next_layer -->|No| final_norm["Final RMSNorm"]
    final_norm --> output["Output hidden_states"]
```

**Sources:** [hnet/modules/isotropic.py:122-187]()

---

# Page: Utilities

# Utilities

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [hnet/modules/utils.py](hnet/modules/utils.py)
- [hnet/utils/__init__.py](hnet/utils/__init__.py)
- [hnet/utils/tokenizers.py](hnet/utils/tokenizers.py)
- [hnet/utils/train.py](hnet/utils/train.py)

</details>



This document covers the utility functions and helper components in the H-Net codebase that support sequence processing, configuration management, training optimizations, and tokenization. These utilities provide essential low-level operations used throughout the H-Net architecture and its training pipeline.

## Overview

The H-Net utilities are distributed across `hnet/modules/utils.py` and `hnet/utils/`. They provide three primary categories of functionality:

1.  **Sequence Processing Utilities**: Functions for handling sequence indexing and batching operations. [hnet/modules/utils.py:6-12]()
2.  **Configuration & Optimization Utilities**: Functions for stage-specific configuration extraction and parameter annotation for optimizers. [hnet/modules/utils.py:14-34]()
3.  **Training & Tokenization Helpers**: Utilities for load balancing loss, parameter grouping, and raw byte-level tokenization. [hnet/utils/train.py:1-91](), [hnet/utils/tokenizers.py:4-30]()

## Sequence Processing Functions

### Sequence Index Generation

The `get_seq_idx` function creates sequence indices from cumulative sequence lengths (`cu_seqlens`). This is critical for kernels that require knowing which sequence a token belongs to within a packed batch.

**Function Signature:**
```python
get_seq_idx(cu_seqlens, device=None)
```

**Implementation Details:**
- It initializes a zero tensor of size `cu_seqlens[-1]`. [hnet/modules/utils.py:7]()
- It places a `1` at every boundary index defined by `cu_seqlens[:-1]`. [hnet/modules/utils.py:8]()
- It performs a `torch.cumsum` to assign a unique integer ID to every token based on its sequence membership. [hnet/modules/utils.py:9]()

Sources: [hnet/modules/utils.py:6-11]()

## Configuration and Optimization

### Stage Configuration Extraction

The `get_stage_cfg` function extracts parameters for a specific stage from a global configuration object. If a configuration field is a list, it selects the element corresponding to `stage_idx`; otherwise, it returns the value as-is. [hnet/modules/utils.py:14-17]()

### Parameter Optimization Annotation

The `apply_optimization_params` function is used to attach metadata to `torch.Tensor` objects. It updates or creates a `_optim` attribute on the parameter. [hnet/modules/utils.py:20-34]() This is extensively used during training to disable weight decay for biases and normalization layers. [hnet/utils/train.py:67-69]()

Sources: [hnet/modules/utils.py:14-34](), [hnet/utils/train.py:67-69]()

## Training Utilities

The `hnet/utils/train.py` file contains logic for managing the training process of H-Net models.

### Load Balancing Loss

The `load_balancing_loss` function computes the loss used to regularize the `RoutingModule`. It ensures that the router doesn't collapse into always predicting boundaries or never predicting boundaries.

**Formula Logic:**
It uses the `boundary_prob` and `boundary_mask` from the `RoutingModuleOutput` to calculate a ratio-based loss that balances the "expert" (downsampling) factor `N`. [hnet/utils/train.py:13-40]()

### Parameter Grouping

The `group_params` function organizes model parameters into dictionaries compatible with PyTorch optimizers (e.g., AdamW). It leverages the `_optim` attribute set by `apply_optimization_params`. [hnet/utils/train.py:43-89]()

Sources: [hnet/utils/train.py:13-89]()

## Byte Tokenization

H-Net uses a `ByteTokenizer` which operates directly on UTF-8 bytes rather than a fixed subword vocabulary.

- **Vocab Size**: 256 (representing all possible byte values). [hnet/utils/tokenizers.py:6]()
- **Special Tokens**: BOS is `254`, EOS is `255`. [hnet/utils/tokenizers.py:7-8]()
- **Encoding**: Converts strings to UTF-8 bytes and prepends/appends special tokens as requested. [hnet/utils/tokenizers.py:11-25]()
- **Decoding**: Converts byte arrays back to strings using UTF-8 decoding. [hnet/utils/tokenizers.py:27-30]()

Sources: [hnet/utils/tokenizers.py:4-30]()

## Utility System Architecture

The following diagram bridges the natural language concepts of sequence management and training to the specific code entities in the utility modules.

```mermaid
graph TD
    subgraph "Sequence Management"
        A["cu_seqlens"] --> B["get_seq_idx"]
        B --> C["seq_idx (torch.Tensor)"]
    end

    subgraph "Training Logic (hnet/utils/train.py)"
        D["RoutingModuleOutput"] --> E["load_balancing_loss"]
        F["HNetForCausalLM"] --> G["group_params"]
        G --> H["Optimizer Param Groups"]
    end

    subgraph "Metadata & Config (hnet/modules/utils.py)"
        I["HNetConfig"] --> J["get_stage_cfg"]
        K["torch.Tensor"] --> L["apply_optimization_params"]
        L --> M["param._optim attribute"]
    end

    subgraph "Data Pipeline"
        N["Raw Text"] --> O["ByteTokenizer.encode"]
        O --> P["input_ids (np.uint8)"]
    end
```

Sources: [hnet/modules/utils.py:6-34](), [hnet/utils/train.py:13-89](), [hnet/utils/tokenizers.py:4-30]()

## Implementation Mapping

The table below maps specific code symbols to their roles in the system.

| Entity | Location | Role |
| :--- | :--- | :--- |
| `get_seq_idx` | `hnet/modules/utils.py` | Converts cumulative sequence lengths to token-wise sequence IDs. |
| `get_stage_cfg` | `hnet/modules/utils.py` | Filters `HNetConfig` for specific hierarchical stages. |
| `apply_optimization_params` | `hnet/modules/utils.py` | Attaches `weight_decay` or `lr` overrides to parameters. |
| `load_balancing_loss` | `hnet/utils/train.py` | Regularizes `RoutingModule` boundary predictions. |
| `group_params` | `hnet/utils/train.py` | Collects parameters into groups based on their `_optim` metadata. |
| `ByteTokenizer` | `hnet/utils/tokenizers.py` | Handles UTF-8 byte-level encoding/decoding without subwords. |

Sources: [hnet/modules/utils.py:1-34](), [hnet/utils/train.py:1-91](), [hnet/utils/tokenizers.py:1-32]()

---

# Page: Usage Guide

# Usage Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [generate.py](generate.py)

</details>



This guide provides practical instructions for using H-Net models for text generation and other sequence modeling tasks. It covers the command-line interface, model loading, configuration, and generation parameters.

For details on the interactive generation script and sampling logic, see [Text Generation](#6.1). For information about available model variants and their training datasets, see [Pretrained Models](#6.2).

## Text Generation Workflow

The primary interface for using H-Net is the `generate.py` script, which provides an interactive command-line interface. The workflow involves loading a pretrained model with its configuration, then generating text autoregressively.

### Generation Pipeline

```mermaid
graph TD
    subgraph "Input Processing"
        PROMPT["User Prompt (String)"]
        BYTE_TOK["ByteTokenizer.encode() [hnet/utils/tokenizers.py]"]
        INPUT_IDS["input_ids (torch.Tensor)"]
    end
    
    subgraph "Model Loading"
        CONFIG_JSON["config.json (Model Configuration)"]
        MODEL_PT["model.pt (Pretrained Weights)"]
        LOAD_FUNC["load_from_pretrained() [generate.py:17-50]"]
        HNET_MODEL["HNetForCausalLM [hnet/models/mixer_seq.py:8]"]
    end
    
    subgraph "Generation Process"
        CACHE["inference_cache (allocate_inference_cache) [generate.py:81-83]"]
        FORWARD["model.forward() (Prefill) [generate.py:87]"]
        STEP["model.step() (Autoregressive) [generate.py:117]"]
        SAMPLING["Top-p Sampling [generate.py:93-108]"]
    end
    
    subgraph "Output Processing"
        TOKENS["Generated Tokens"]
        DECODE["ByteTokenizer.decode() [generate.py:195]"]
        OUTPUT["Generated Text (String)"]
    end
    
    PROMPT --> BYTE_TOK
    BYTE_TOK --> INPUT_IDS
    
    CONFIG_JSON --> LOAD_FUNC
    MODEL_PT --> LOAD_FUNC
    LOAD_FUNC --> HNET_MODEL
    
    INPUT_IDS --> CACHE
    HNET_MODEL --> CACHE
    CACHE --> FORWARD
    FORWARD --> STEP
    STEP --> SAMPLING
    SAMPLING --> STEP
    
    SAMPLING --> TOKENS
    TOKENS --> DECODE
    DECODE --> OUTPUT
```

Sources: [generate.py:17-121](), [README.md:68-76]()

## Model Loading and Configuration

H-Net models are loaded using the `load_from_pretrained` function [generate.py:17-50](), which requires both a model checkpoint file (`.pt`) and a configuration file (`.json`). The configuration system uses specific dataclasses to define model parameters.

### Configuration Loading Process

```mermaid
graph TD
    subgraph "Configuration Files"
        CONFIG_JSON["hnet_2stage_XL.json [configs/]"]
        ATTN_CFG_DATA["attn_cfg Section"]
        SSM_CFG_DATA["ssm_cfg Section"]
    end
    
    subgraph "Configuration Classes"
        ATTN_CONFIG["AttnConfig [hnet/models/config_hnet.py]"]
        SSM_CONFIG["SSMConfig [hnet/models/config_hnet.py]"]
        HNET_CONFIG["HNetConfig [hnet/models/config_hnet.py]"]
    end
    
    subgraph "Model Instantiation"
        MODEL_CLASS["HNetForCausalLM [hnet/models/mixer_seq.py]"]
        STATE_DICT["torch.load() [generate.py:45-47]"]
        LOADED_MODEL["model.load_state_dict() [generate.py:48]"]
    end
    
    CONFIG_JSON --> ATTN_CFG_DATA
    CONFIG_JSON --> SSM_CFG_DATA
    
    ATTN_CFG_DATA --> ATTN_CONFIG
    SSM_CFG_DATA --> SSM_CONFIG
    
    ATTN_CONFIG --> HNET_CONFIG
    SSM_CONFIG --> HNET_CONFIG
    HNET_CONFIG --> MODEL_CLASS
    
    MODEL_CLASS --> STATE_DICT
    STATE_DICT --> LOADED_MODEL
```

Sources: [generate.py:27-50](), [hnet/models/config_hnet.py:1-34]()

## Generation Parameters and Control

The `generate` function [generate.py:53-121]() provides several parameters for controlling text generation behavior. These parameters affect the randomness and length of the output.

### Generation Parameters

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `max_tokens` | `int` | 1024 | Maximum number of tokens to generate [generate.py:56]() |
| `temperature` | `float` | 1.0 | Sampling temperature (higher = more random) [generate.py:57]() |
| `top_p` | `float` | 0.9 | Nucleus sampling threshold [generate.py:58]() |

### Sampling Process

The generation process uses nucleus sampling (top-p) with temperature scaling:
1. **Temperature Scaling**: Logits are divided by temperature before softmax [generate.py:89]().
2. **Top-p Filtering**: Tokens with cumulative probability exceeding `top_p` are masked with `-inf` [generate.py:93-105]().
3. **Multinomial Sampling**: The next token is sampled from the resulting distribution [generate.py:108]().

Sources: [generate.py:53-121]()

## Byte-Level Tokenization

H-Net uses the `ByteTokenizer` [hnet/utils/tokenizers.py](), which operates directly on UTF-8 bytes. This provides a fixed vocabulary size of 256 bytes plus special tokens.

### Tokenizer Properties
- **Vocabulary**: 256 bytes [generate.py:165]().
- **Special Tokens**: Includes `eos_idx` for sequence termination [generate.py:110]().
- **Buffering**: Since UTF-8 characters can be multi-byte, the generation loop maintains a buffer `buf` [generate.py:179]() and only prints when a valid UTF-8 sequence is formed [generate.py:193-202]().

Sources: [generate.py:73-76](), [generate.py:179-202]()

## Command-Line Interface

The `generate.py` script provides a CLI for interacting with the models.

### Basic Usage
```bash
python generate.py --model-path hnet_2stage_XL.pt --config-path configs/hnet_2stage_XL.json
```

### Command-Line Arguments
| Argument | Required | Description |
|----------|----------|-------------|
| `--model-path` | Yes | Path to the `.pt` checkpoint [generate.py:125-130]() |
| `--config-path` | Yes | Path to the `.json` configuration [generate.py:131-136]() |
| `--max-tokens` | No | Maximum generation length (Default: 1024) [generate.py:137-142]() |
| `--temperature` | No | Randomness control (Default: 1.0) [generate.py:143-148]() |
| `--top-p` | No | Nucleus sampling threshold (Default: 1.0) [generate.py:149-154]() |

Sources: [generate.py:124-155](), [README.md:73-76]()

## Error Handling and Compatibility

The script includes logic to handle different environment setups:
- **PyTorch Versioning**: Uses `weights_only=False` and `safe_globals` for PyTorch >= 2.6 to handle `ListConfig` objects within checkpoints [generate.py:42-47]().
- **Device Selection**: Automatically selects `cuda` if available, otherwise defaults to `cpu` [generate.py:37]().
- **Dtype**: Defaults to `torch.bfloat16` for inference [generate.py:38]().

Sources: [generate.py:37-48]()

---

# Page: Text Generation

# Text Generation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [generate.py](generate.py)
- [hnet/utils/tokenizers.py](hnet/utils/tokenizers.py)

</details>



This document covers H-Net's text generation capabilities, specifically the interactive text generation interface provided by the `generate.py` script. This system enables users to generate text from H-Net models using various sampling strategies and provides a command-line interface for interactive text generation.

For information about the underlying language model architecture, see [Language Model Interface](3.2). For details about model configurations and variants, see [Model Variants](4.2).

## System Overview

The H-Net text generation system consists of three main components: a byte-level tokenizer, a model loading system, and an interactive generation interface. The system is designed to work with pretrained H-Net models and provides streaming text generation with configurable sampling parameters.

### Text Generation Architecture

```mermaid
graph TB
    subgraph "Input Processing"
        CLI_INPUT["User Input Prompt"]
        BYTE_TOKENIZER["ByteTokenizer"]
        ENCODED_TOKENS["Encoded Tokens"]
    end
    
    subgraph "Model Loading"
        CONFIG_JSON["Model Config JSON"]
        MODEL_CHECKPOINT["Model Checkpoint .pt"]
        LOAD_FROM_PRETRAINED["load_from_pretrained()"]
        HNET_MODEL["HNetForCausalLM"]
    end
    
    subgraph "Generation Pipeline"
        GENERATE_FUNC["generate()"]
        INFERENCE_CACHE["allocate_inference_cache()"]
        MODEL_FORWARD["model.forward()"]
        MODEL_STEP["model.step()"]
    end
    
    subgraph "Sampling & Output"
        TEMPERATURE["Temperature Scaling"]
        TOP_P["Top-p Sampling"]
        TOKEN_SAMPLING["torch.multinomial()"]
        STREAMING_OUTPUT["Streaming Text Output"]
    end
    
    CLI_INPUT --> BYTE_TOKENIZER
    BYTE_TOKENIZER --> ENCODED_TOKENS
    ENCODED_TOKENS --> GENERATE_FUNC
    
    CONFIG_JSON --> LOAD_FROM_PRETRAINED
    MODEL_CHECKPOINT --> LOAD_FROM_PRETRAINED
    LOAD_FROM_PRETRAINED --> HNET_MODEL
    HNET_MODEL --> GENERATE_FUNC
    
    GENERATE_FUNC --> INFERENCE_CACHE
    GENERATE_FUNC --> MODEL_FORWARD
    GENERATE_FUNC --> MODEL_STEP
    
    MODEL_FORWARD --> TEMPERATURE
    MODEL_STEP --> TEMPERATURE
    TEMPERATURE --> TOP_P
    TOP_P --> TOKEN_SAMPLING
    TOKEN_SAMPLING --> STREAMING_OUTPUT
    
    STREAMING_OUTPUT --> BYTE_TOKENIZER
```

**Sources:** [generate.py:1-206]()

## ByteTokenizer

The text generation system uses a custom `ByteTokenizer` class [hnet/utils/tokenizers.py:4-32]() that operates at the byte level, providing a vocabulary size of 256 tokens. This tokenizer handles UTF-8 encoding and includes special tokens for beginning-of-sequence (BOS) and end-of-sequence (EOS).

### Tokenizer Configuration

| Parameter | Value | Description |
|-----------|-------|-------------|
| `vocab_size` | 256 | Total vocabulary size [hnet/utils/tokenizers.py:6]() |
| `bos_idx` | 254 | Beginning-of-sequence token [hnet/utils/tokenizers.py:7]() |
| `eos_idx` | 255 | End-of-sequence token [hnet/utils/tokenizers.py:8]() |
| `dtype` | `np.uint8` | Data type for tokens [hnet/utils/tokenizers.py:9]() |

### Tokenization Process

```mermaid
graph LR
    subgraph "Encoding Process"
        TEXT["Input Text String"]
        UTF8["UTF-8 Bytes"]
        BOS_EOS["Add BOS/EOS Tokens"]
        UINT8_ARRAY["uint8 Array"]
    end
    
    subgraph "Decoding Process"
        TOKENS["Token Array"]
        BYTEARRAY["Byte Array"]
        DECODED_TEXT["Decoded Text"]
    end
    
    TEXT --> UTF8
    UTF8 --> BOS_EOS
    BOS_EOS --> UINT8_ARRAY
    
    TOKENS --> BYTEARRAY
    BYTEARRAY --> DECODED_TEXT
    
    subgraph "ByteTokenizer Methods"
        ENCODE["ByteTokenizer.encode()"]
        DECODE["ByteTokenizer.decode()"]
    end
    
    ENCODE --> UTF8
    DECODE --> BYTEARRAY
```

**Sources:** [hnet/utils/tokenizers.py:11-30]()

## Model Loading System

The `load_from_pretrained()` function [generate.py:17-50]() handles loading H-Net models from checkpoint files and configuration files. It creates the appropriate configuration objects and initializes the model with the correct device and data type settings.

### Loading Process

```mermaid
graph TB
    subgraph "Configuration Loading"
        CONFIG_FILE["model_config.json"]
        JSON_LOAD["json.load()"]
        ATTN_CONFIG["AttnConfig"]
        SSM_CONFIG["SSMConfig"]
        HNET_CONFIG["HNetConfig"]
    end
    
    subgraph "Model Initialization"
        DEVICE_SELECT["Device Selection"]
        MODEL_CREATE["HNetForCausalLM()"]
        MODEL_EVAL["model.eval()"]
    end
    
    subgraph "Checkpoint Loading"
        CHECKPOINT_FILE["model.pt"]
        TORCH_LOAD["torch.load()"]
        SAFE_GLOBALS["safe_globals"]
        LOAD_STATE_DICT["load_state_dict()"]
    end
    
    CONFIG_FILE --> JSON_LOAD
    JSON_LOAD --> ATTN_CONFIG
    JSON_LOAD --> SSM_CONFIG
    ATTN_CONFIG --> HNET_CONFIG
    SSM_CONFIG --> HNET_CONFIG
    
    HNET_CONFIG --> DEVICE_SELECT
    DEVICE_SELECT --> MODEL_CREATE
    MODEL_CREATE --> MODEL_EVAL
    
    CHECKPOINT_FILE --> TORCH_LOAD
    TORCH_LOAD --> SAFE_GLOBALS
    SAFE_GLOBALS --> LOAD_STATE_DICT
    LOAD_STATE_DICT --> MODEL_EVAL
```

**Sources:** [generate.py:28-48]()

## Text Generation Function

The core `generate()` function [generate.py:53-121]() implements streaming text generation with configurable sampling parameters. It uses an inference cache for efficient generation and yields tokens as they are produced.

### Generation Parameters

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `max_tokens` | int | 1024 | Maximum number of tokens to generate [generate.py:56]() |
| `temperature` | float | 1.0 | Sampling temperature (higher = more random) [generate.py:57]() |
| `top_p` | float | 0.9 | Top-p sampling threshold [generate.py:58]() |

### Sampling Implementation

The generation function implements nucleus sampling (top-p) with temperature scaling:

```mermaid
graph TB
    subgraph "Logit Processing"
        MODEL_LOGITS["output.logits"]
        TEMPERATURE_SCALE["logits / temperature"]
        SORTED_LOGITS["torch.sort()"]
    end
    
    subgraph "Top-p Filtering"
        CUMULATIVE_PROBS["torch.cumsum()"]
        THRESHOLD_FILTER["cumulative_probs > top_p"]
        MASK_LOGITS["logits[indices_to_remove] = -inf"]
    end
    
    subgraph "Token Sampling"
        SOFTMAX["torch.softmax()"]
        MULTINOMIAL["torch.multinomial()"]
        NEXT_TOKEN["Selected Token"]
    end
    
    MODEL_LOGITS --> TEMPERATURE_SCALE
    TEMPERATURE_SCALE --> SORTED_LOGITS
    SORTED_LOGITS --> CUMULATIVE_PROBS
    CUMULATIVE_PROBS --> THRESHOLD_FILTER
    THRESHOLD_FILTER --> MASK_LOGITS
    MASK_LOGITS --> SOFTMAX
    SOFTMAX --> MULTINOMIAL
    MULTINOMIAL --> NEXT_TOKEN
```

**Sources:** [generate.py:89-108]()

## Interactive CLI Interface

The command-line interface [generate.py:123-206]() provides an interactive text generation experience with configurable parameters. Users can specify model paths, generation parameters, and engage in continuous text generation sessions.

### Command-Line Arguments

| Argument | Required | Description |
|----------|----------|-------------|
| `--model-path` | Yes | Path to model checkpoint (.pt file) [generate.py:126-130]() |
| `--config-path` | Yes | Path to model configuration (.json file) [generate.py:131-136]() |
| `--max-tokens` | No | Maximum tokens to generate (default: 1024) [generate.py:138-142]() |
| `--temperature` | No | Sampling temperature (default: 1.0) [generate.py:143-148]() |
| `--top-p` | No | Top-p sampling parameter (default: 1.0) [generate.py:149-154]() |

### Interactive Generation Loop

```mermaid
graph TB
    subgraph "CLI Startup"
        PARSE_ARGS["argparse.ArgumentParser()"]
        LOAD_MODEL["load_from_pretrained()"]
        INIT_TOKENIZER["ByteTokenizer()"]
    end
    
    subgraph "Interactive Loop"
        PROMPT_INPUT["input('Prompt: ')"]
        GENERATE_CALL["generate()"]
        TOKEN_YIELD["Token Yielding"]
        DECODE_BUFFER["Decode Buffer"]
        DISPLAY_OUTPUT["Print Output"]
    end
    
    subgraph "Output Processing"
        TOKEN_BUFFER["buf.append(token)"]
        DECODE_ATTEMPT["tokenizer.decode()"]
        UTF8_HANDLING["UTF-8 Error Handling"]
        FLUSH_OUTPUT["flush=True"]
    end
    
    PARSE_ARGS --> LOAD_MODEL
    LOAD_MODEL --> INIT_TOKENIZER
    INIT_TOKENIZER --> PROMPT_INPUT
    
    PROMPT_INPUT --> GENERATE_CALL
    GENERATE_CALL --> TOKEN_YIELD
    TOKEN_YIELD --> TOKEN_BUFFER
    TOKEN_BUFFER --> DECODE_ATTEMPT
    DECODE_ATTEMPT --> UTF8_HANDLING
    UTF8_HANDLING --> DISPLAY_OUTPUT
    DISPLAY_OUTPUT --> FLUSH_OUTPUT
    FLUSH_OUTPUT --> PROMPT_INPUT
```

**Sources:** [generate.py:167-203]()

## Inference Cache Management

The text generation system uses H-Net's inference cache mechanism for efficient autoregressive generation. The cache is allocated based on the input sequence length and maximum generation length [generate.py:81-83]().

### Cache Allocation

The system calls `model.allocate_inference_cache()` with the batch size, total sequence length (input + max generation tokens), and data type. This cache is then passed to both `model.forward()` for the initial prompt processing and `model.step()` for subsequent token generation.

### Generation Flow

1. **Initial Forward Pass**: Process the entire input prompt with `model.forward()` [generate.py:87]().
2. **Autoregressive Generation**: Generate tokens one by one using `model.step()` [generate.py:117]().
3. **Cache Reuse**: Maintain hidden states and attention keys/values across steps via the `inference_cache`.

**Sources:** [generate.py:81-87](), [generate.py:116-117]()

## UTF-8 Handling and Streaming

The streaming output implementation handles UTF-8 multi-byte character sequences by maintaining a token buffer and attempting to decode partial sequences [generate.py:188-202](). This ensures that multi-byte characters are displayed correctly without artifacts.

### Buffer Management

The system maintains a buffer of recent tokens (`buf`) and attempts to decode increasingly longer subsequences until a valid UTF-8 sequence is found. This approach handles the case where multi-byte UTF-8 characters are split across token boundaries by catching decoding errors and waiting for more tokens [generate.py:193-202]().

**Sources:** [generate.py:179-202]()

---

# Page: Pretrained Models

# Pretrained Models

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [assets/chinese.gif](assets/chinese.gif)
- [assets/code.gif](assets/code.gif)
- [assets/english.gif](assets/english.gif)
- [assets/korean.gif](assets/korean.gif)

</details>



This document covers the available pretrained H-Net models, their specifications, training datasets, and how to load and use them. The pretrained models are hosted on Hugging Face and can be used directly with the H-Net codebase for text generation tasks.

For information about text generation using these models, see [6.1 Text Generation](). For details about the configuration system that defines these models, see [4. Configuration System]().

## Available Models

H-Net provides six pretrained models across different sizes, architectures, and domain specializations. All models are available on Hugging Face under the `cartesia-ai` organization.

### Model Architecture Variants

The relationship between the Hugging Face weights, local configuration files, and the internal model classes is illustrated below:

**Data Flow: From Checkpoint to HNet Instance**

```mermaid
graph TD
    subgraph HF["Hugging Face Repository (cartesia-ai)"]
        hnet_1stage_L["hnet_1stage_L"]
        hnet_1stage_XL["hnet_1stage_XL"]
        hnet_2stage_L["hnet_2stage_L"]
        hnet_2stage_XL["hnet_2stage_XL"]
        hnet_2stage_XL_chinese["hnet_2stage_XL_chinese"]
        hnet_2stage_XL_code["hnet_2stage_XL_code"]
    end
    
    subgraph ConfigFiles["Configuration Files (configs/*.json)"]
        config_1stage_L["hnet_1stage_L.json"]
        config_1stage_XL["hnet_1stage_XL.json"]
        config_2stage_L["hnet_2stage_L.json"]
        config_2stage_XL["hnet_2stage_XL.json"]
        config_2stage_XL_chinese["hnet_2stage_XL_chinese.json"]
        config_2stage_XL_code["hnet_2stage_XL_code.json"]
    end
    
    subgraph CodeEntities["Code Entity Space"]
        HNetConfig["HNetConfig (hnet/models/config_hnet.py)"]
        HNetForCausalLM["HNetForCausalLM (hnet/models/mixer_seq.py)"]
        HNet["HNet (hnet/models/hnet.py)"]
    end
    
    hnet_1stage_L -.-> config_1stage_L
    hnet_1stage_XL -.-> config_1stage_XL
    hnet_2stage_L -.-> config_2stage_L
    hnet_2stage_XL -.-> config_2stage_XL
    
    config_1stage_L --> HNetConfig
    config_1stage_XL --> HNetConfig
    HNetConfig --> HNet
    HNet --> HNetForCausalLM
```

Sources: [README.md:58-65](), [hnet/models/config_hnet.py:22-68](), [hnet/models/hnet.py:175-188](), [hnet/models/mixer_seq.py:25-35]()

### Model Specifications

The models are compute-matched to standard GPT-3 configurations to allow for direct performance comparisons.

| Model Name | Architecture | Size | Compute Match | Domain | Configuration File |
|------------|-------------|------|---------------|---------|-------------------|
| `hnet_1stage_L` | 1-stage | Large | GPT-3 Large | General | `configs/hnet_1stage_L.json` |
| `hnet_1stage_XL` | 1-stage | XL | GPT-3 XL | General | `configs/hnet_1stage_XL.json` |
| `hnet_2stage_L` | 2-stage | Large | GPT-3 Large | General | `configs/hnet_2stage_L.json` |
| `hnet_2stage_XL` | 2-stage | XL | GPT-3 XL | General | `configs/hnet_2stage_XL.json` |
| `hnet_2stage_XL_chinese` | 2-stage | XL | GPT-3 XL | Chinese | `configs/hnet_2stage_XL_chinese.json` |
| `hnet_2stage_XL_code` | 2-stage | XL | GPT-3 XL | Code | `configs/hnet_2stage_XL_code.json` |

Sources: [README.md:58-65]()

## Training Datasets

The models are trained on large-scale datasets optimized for their respective languages and domains.

### Dataset Mapping

```mermaid
graph LR
    subgraph Datasets["Training Datasets"]
        FineWebEdu["FineWeb-Edu<br/>100B Tokens"]
        FineWebEduChinese["FineWeb-Edu Chinese V2.1<br/>46B Tokens"]
        PileGithub["Pile Github<br/>46B Tokens"]
    end
    
    subgraph GeneralModels["General English Models"]
        hnet_1stage_L_train["hnet_1stage_L"]
        hnet_1stage_XL_train["hnet_1stage_XL"]
        hnet_2stage_L_train["hnet_2stage_L"]
        hnet_2stage_XL_train["hnet_2stage_XL"]
    end
    
    subgraph SpecializedModels["Specialized Models"]
        hnet_2stage_XL_chinese_train["hnet_2stage_XL_chinese"]
        hnet_2stage_XL_code_train["hnet_2stage_XL_code"]
    end
    
    FineWebEdu --> hnet_1stage_L_train
    FineWebEdu --> hnet_1stage_XL_train
    FineWebEdu --> hnet_2stage_L_train
    FineWebEdu --> hnet_2stage_XL_train
    
    FineWebEduChinese --> hnet_2stage_XL_chinese_train
    PileGithub --> hnet_2stage_XL_code_train
```

Sources: [README.md:61-63]()

## Using Pretrained Models

### Loading Models with generate.py

The `generate.py` script provides the primary interface for loading and using pretrained models. It requires both the weights file (`.pt`) and the architecture definition (`.json`).

**CLI Syntax:**
```bash
python generate.py --model-path [MODEL_CKPT] --config-path [CONFIG]
```

**Example for 2-stage XL Model:**
```bash
python generate.py --model-path hnet_2stage_XL.pt --config-path configs/hnet_2stage_XL.json --max-tokens 1024 --temperature 1.0 --top-p 1.0
```

Sources: [README.md:73-76]()

### Model Initialization Flow

When `generate.py` is executed, it orchestrates the instantiation of the hierarchical architecture by mapping JSON configurations to the `HNetConfig` dataclass, which then guides the construction of the `HNet` backbone and the `HNetForCausalLM` wrapper.

**Sequence Logic: Natural Language Space to Code Entity Space**

```mermaid
sequenceDiagram
    participant CLI as generate.py CLI
    participant Config as HNetConfig
    participant Model as HNetForCausalLM
    participant Weights as torch.load(model_path)

    CLI->>Config: Load JSON via OmegaConf
    CLI->>Weights: Load state_dict from .pt
    CLI->>Model: Instantiate with Config
    Model->>Model: load_state_dict(Weights)
    CLI->>Model: generate(prompt)
```

Sources: [generate.py:1-23](), [hnet/models/mixer_seq.py:25-35](), [hnet/models/config_hnet.py:22-68]()

### Configuration File Structure

Each pretrained model has a corresponding configuration file in the `configs/` directory. These files are essential because H-Net uses a dynamic `arch_layout` to define the hierarchy levels.

Key parameters defined in these configs:
- **`d_model`**: The hidden dimension size.
- **`arch_layout`**: A list of strings (e.g., `["I", "H", "I"]`) defining where isotropic ("I") blocks and hierarchical ("H") stages occur.
- **`ssm_cfg`**: Parameters for the Mamba-based sequence mixers.
- **`attn_cfg`**: Parameters for the Multi-Head Attention blocks.

Sources: [hnet/models/config_hnet.py:22-68](), [README.md:65]()

## Model Access and Distribution

All pretrained models are distributed through Hugging Face Hub under the `cartesia-ai` organization. 

- **Format**: Weights are provided as standard PyTorch `.pt` checkpoints.
- **Initialization**: Users must ensure the `config-path` matches the model size (e.g., use `configs/hnet_2stage_XL.json` for `hnet_2stage_XL.pt`).
- **Optimization**: Pretrained weights are compatible with the optimized kernels in `mamba_ssm` and `flash_attn`.

Sources: [README.md:58-65](), [README.md:49-54]()

---

# Page: Development

# Development

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [LICENSE](LICENSE)
- [pyproject.toml](pyproject.toml)

</details>



This document provides essential information for developers working on or extending the H-Net codebase. It covers the package organization, dependency management, build system, and development environment setup.

For details on the package organization and module hierarchy, see [Project Structure](#7.1). For details on dependencies and the build system, see [Dependencies and Setup](#7.2).

## Package Organization

The H-Net codebase follows a modular structure with clear separation between core models, building blocks, and utilities. The package is organized to support both internal development and external usage through well-defined interfaces.

```mermaid
graph TD
    subgraph "hnet Package"
        INIT["hnet/__init__.py"]
        
        subgraph "models/"
            MODELS_INIT["models/__init__.py"]
            CONFIG_HNET["config_hnet.py"]
            HNET_PY["hnet.py"]
            MIXER_SEQ["mixer_seq.py"]
        end
        
        subgraph "modules/"
            MODULES_INIT["modules/__init__.py"]
            DC_PY["dc.py"]
            ISOTROPIC_PY["isotropic.py"]
            MHA_PY["mha.py"]
            MLP_PY["mlp.py"]
            BLOCK_PY["block.py"]
            ROTARY_PY["rotary.py"]
            UTILS_PY["utils.py"]
        end
    end
    
    subgraph "Root Level"
        PYPROJECT["pyproject.toml"]
        GENERATE["generate.py"]
        CONFIGS_DIR["configs/"]
        README["README.md"]
    end
    
    INIT --> MIXER_SEQ
    INIT --> MODULES_INIT
    MODELS_INIT --> CONFIG_HNET
    MODELS_INIT --> HNET_PY
    MODELS_INIT --> MIXER_SEQ
    
    PYPROJECT --> INIT
    GENERATE --> MIXER_SEQ
    CONFIGS_DIR --> CONFIG_HNET
```

**Package Structure Overview:**

| Package/Module | Purpose | Key Exports |
|----------------|---------|-------------|
| `hnet` | Main package entry point | `HNetForCausalLM`, all modules |
| `hnet.models` | Core model implementations | `HNet`, `HNetConfig`, `AttnConfig`, `SSMConfig` |
| `hnet.modules` | Building block components | Attention, MLP, blocks, utilities |
| `configs/` | Model configuration files | JSON configuration files for different variants |

For details, see [Project Structure](#7.1).

Sources: [pyproject.toml:27-30](), [hnet/models/__init__.py:1-7]()

## Dependencies and Build System

H-Net uses a modern Python packaging approach with `pyproject.toml` for configuration. The project has specific requirements for deep learning frameworks and optimization libraries.

```mermaid
graph TD
    subgraph "Core Dependencies"
        TORCH["torch>=2.5.1"]
        TRITON["triton>=3.2.0"]
    end
    
    subgraph "Specialized Components"
        MAMBA["mamba_ssm<br/>State Space Models"]
        FLASH_ATTN["flash_attn==2.8.0.post2<br/>Optimized Attention"]
        CAUSAL_CONV1D["causal_conv1d<br/>Causal Convolutions"]
    end
    
    subgraph "Utilities"
        EINOPS["einops<br/>Tensor Operations"]
        OPTREE["optree<br/>Tree Operations"]
        REGEX["regex<br/>Pattern Matching"]
        OMEGACONF["omegaconf<br/>Configuration"]
    end
    
    subgraph "Build Requirements"
        SETUPTOOLS["setuptools>=61.0.0"]
        WHEEL["wheel"]
        PACKAGING["packaging"]
        NINJA["ninja"]
    end
    
    TORCH --> MAMBA
    TORCH --> FLASH_ATTN
    TORCH --> CAUSAL_CONV1D
    TRITON --> FLASH_ATTN
```

**Key Dependencies:**

| Category | Package | Version | Purpose |
|----------|---------|---------|---------|
| Core ML | `torch` | >=2.5.1 | Deep learning framework |
| Optimization | `triton` | >=3.2.0 | GPU kernel optimization |
| State Space | `mamba_ssm` | git+specific commit | Mamba SSM implementation |
| Attention | `flash_attn` | 2.8.0.post2 | Memory-efficient attention |
| Convolution | `causal_conv1d` | git+specific commit | Causal convolutions |

For details, see [Dependencies and Setup](#7.2).

Sources: [pyproject.toml:13-23]()

## Project Configuration

The project uses `pyproject.toml` for comprehensive configuration, including metadata, dependencies, and build settings.

**Project Metadata:**
- **Name**: `hnet` [pyproject.toml:2-2]()
- **Version**: `0.0.1` [pyproject.toml:3-3]()
- **Python Requirements**: `>=3.9` [pyproject.toml:12-12]()
- **Authors**: Sukjun Hwang, Brandon Wang, Albert Gu [pyproject.toml:5-9]()
- **Repository**: https://github.com/goombalab/hnet [pyproject.toml:25-25]()

**Build System:**
- **Build Backend**: `setuptools.build_meta` [pyproject.toml:40-40]()
- **Package Discovery**: Includes `hnet*` packages, excludes `tests*` [pyproject.toml:27-30]()
- **Build Requirements**: setuptools, wheel, torch, packaging, ninja [pyproject.toml:33-39]()

Sources: [pyproject.toml:1-40]()

## Development Environment Setup

Setting up a development environment requires careful attention to dependency versions, particularly for the specialized deep learning components.

**Prerequisites:**
- Python 3.9 or higher [pyproject.toml:12-12]()
- CUDA-compatible GPU (required for `flash_attn` and `triton` kernels)
- Git (for dependency installation from specific commits)

**Installation Steps:**

1. **Clone the repository**
2. **Install in development mode** - Use `pip install -e .` to install the package in editable mode.
3. **Verify GPU dependencies** - Ensure CUDA toolkit compatibility with `torch` and `triton` versions.
4. **Test core functionality** - Run basic imports to verify installation of `mamba_ssm` and `flash_attn`.

**Development Dependencies:**

The project depends on specific commits from external repositories to ensure stability:
- `mamba_ssm` at commit `a6a1dae6efbf804c9944a0c2282b437deb4886d8` [pyproject.toml:16-16]()
- `causal_conv1d` at commit `e940ead2fd962c56854455017541384909ca669f` [pyproject.toml:18-18]()

For details, see [Dependencies and Setup](#7.2).

Sources: [pyproject.toml:12-23]()

## Extension Points

H-Net provides several well-defined extension points for developers looking to customize or extend the system:

```mermaid
graph TD
    subgraph "Configuration Extensions"
        HNET_CONFIG["HNetConfig"]
        ATTN_CONFIG["AttnConfig"] 
        SSM_CONFIG["SSMConfig"]
    end
    
    subgraph "Model Extensions"
        HNET_CORE["HNet"]
        MIXER_SEQ["HNetForCausalLM"]
        CUSTOM_MODELS["Custom Models"]
    end
    
    subgraph "Module Extensions"
        ROUTING["RoutingModule"]
        CHUNKING["ChunkLayer/DeChunkLayer"]
        ISOTROPIC["Isotropic"]
        CUSTOM_BLOCKS["Custom Blocks"]
    end
    
    subgraph "Component Extensions"
        MHA["CausalMHA"]
        MLP["SwiGLU"]
        BLOCK_FACTORY["create_block"]
        CUSTOM_COMPONENTS["Custom Components"]
    end
    
    HNET_CONFIG --> HNET_CORE
    ATTN_CONFIG --> MHA
    SSM_CONFIG --> ROUTING
    
    HNET_CORE --> MIXER_SEQ
    MIXER_SEQ --> CUSTOM_MODELS
    
    HNET_CORE --> ROUTING
    HNET_CORE --> CHUNKING
    HNET_CORE --> ISOTROPIC
    
    ISOTROPIC --> CUSTOM_BLOCKS
    BLOCK_FACTORY --> CUSTOM_COMPONENTS
    
    CUSTOM_MODELS --> CUSTOM_BLOCKS
    CUSTOM_BLOCKS --> CUSTOM_COMPONENTS
```

**Primary Extension Points:**

1. **Configuration System** - Extend `HNetConfig`, `AttnConfig`, or `SSMConfig` for new model variants.
2. **Model Architecture** - Subclass `HNet` or `HNetForCausalLM` for architectural modifications.
3. **Processing Modules** - Implement custom routing, chunking, or isotropic components.
4. **Building Blocks** - Create custom attention mechanisms, MLPs, or composite blocks using the `create_block` factory.
5. **Utilities** - Extend utility functions for specialized sequence processing or tokenization.

Sources: [hnet/models/__init__.py:1-7](), [hnet/modules/__init__.py:1-8]()

---

# Page: Project Structure

# Project Structure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [hnet/__init__.py](hnet/__init__.py)
- [hnet/models/__init__.py](hnet/models/__init__.py)
- [hnet/modules/__init__.py](hnet/modules/__init__.py)
- [hnet/utils/__init__.py](hnet/utils/__init__.py)

</details>



This document explains the organization of the H-Net codebase, detailing the package hierarchy, module relationships, and key entry points. The structure is designed to separate core model implementations from reusable building blocks, with a flexible configuration system supporting multiple model variants.

## Package Organization

The H-Net repository follows a hierarchical package structure that separates concerns between core models, reusable modules, and configuration management:

```mermaid
graph TD
    subgraph "Repository Root"
        README["README.md"]
        GENERATE["generate.py"]
        SETUP["setup.py"]
        CONFIGS_DIR["configs/"]
        HNET_PKG["hnet/"]
        ASSETS_DIR["assets/"]
    end
    
    subgraph "hnet/ Package"
        HNET_INIT["__init__.py"]
        MODELS_DIR["models/"]
        MODULES_DIR["modules/"]
        UTILS_DIR["utils/"]
    end
    
    subgraph "hnet/models/"
        MODELS_INIT["__init__.py"]
        CONFIG_HNET["config_hnet.py"]
        HNET_PY["hnet.py"]
        MIXER_SEQ["mixer_seq.py"]
    end
    
    subgraph "hnet/modules/"
        MODULES_INIT["__init__.py"]
        BLOCK["block.py"]
        DC["dc.py"]
        ISO["isotropic.py"]
        MHA["mha.py"]
        MLP["mlp.py"]
        ROTARY["rotary.py"]
        UTILS["utils.py"]
    end

    subgraph "hnet/utils/"
        UTILS_INIT["__init__.py"]
        TOKENIZERS["tokenizers.py"]
        TRAIN["train.py"]
    end
    
    subgraph "configs/"
        CONFIG_1L["hnet_1stage_L.json"]
        CONFIG_1XL["hnet_1stage_XL.json"]
        CONFIG_2L["hnet_2stage_L.json"]
        CONFIG_2XL["hnet_2stage_XL.json"]
        CONFIG_CN["hnet_2stage_XL_chinese.json"]
        CONFIG_CODE["hnet_2stage_XL_code.json"]
    end
    
    HNET_PKG --> HNET_INIT
    HNET_PKG --> MODELS_DIR
    HNET_PKG --> MODULES_DIR
    HNET_PKG --> UTILS_DIR
    MODELS_DIR --> MODELS_INIT
    MODELS_DIR --> CONFIG_HNET
    MODELS_DIR --> HNET_PY
    MODELS_DIR --> MIXER_SEQ
    MODULES_DIR --> MODULES_INIT
    MODULES_DIR --> BLOCK
    MODULES_DIR --> DC
    MODULES_DIR --> ISO
    MODULES_DIR --> MHA
    MODULES_DIR --> MLP
    MODULES_DIR --> ROTARY
    MODULES_DIR --> UTILS
    UTILS_DIR --> UTILS_INIT
    UTILS_DIR --> TOKENIZERS
    UTILS_DIR --> TRAIN
```

**Sources:** [hnet/__init__.py:1-3](), [hnet/models/__init__.py:1-8](), [hnet/modules/__init__.py:1-5](), [hnet/utils/__init__.py:1-3]()

## Core Package Structure

The main `hnet` package is organized into three primary subpackages:

| Subpackage | Purpose | Key Components |
|------------|---------|----------------|
| `hnet/models/` | Core model implementations and configuration classes | `HNet`, `HNetForCausalLM`, `HNetConfig` |
| `hnet/modules/` | Reusable building blocks and components | `Block`, `CausalMHA`, `SwiGLU`, dynamic chunking |
| `hnet/utils/` | Training and data processing utilities | `ByteTokenizer`, `group_params`, `load_balancing_loss` |

### Models Package

The `models` subpackage contains the core H-Net architecture implementations:

```mermaid
graph TB
    subgraph "hnet/models/"
        CONFIG_HNET["config_hnet.py<br/>Configuration Classes"]
        HNET_PY["hnet.py<br/>Core HNet Model"]
        MIXER_SEQ["mixer_seq.py<br/>Language Model Interface"]
        MODELS_INIT["__init__.py<br/>Package Exports"]
    end
    
    subgraph "Exported Classes"
        HNET_CONFIG["HNetConfig"]
        ATTN_CONFIG["AttnConfig"] 
        SSM_CONFIG["SSMConfig"]
        HNET_MODEL["HNet"]
        HNET_CAUSAL["HNetForCausalLM"]
    end
    
    CONFIG_HNET --> HNET_CONFIG
    CONFIG_HNET --> ATTN_CONFIG
    CONFIG_HNET --> SSM_CONFIG
    HNET_PY --> HNET_MODEL
    MIXER_SEQ --> HNET_CAUSAL
    MODELS_INIT --> HNET_CONFIG
    MODELS_INIT --> ATTN_CONFIG
    MODELS_INIT --> SSM_CONFIG
    MODELS_INIT --> HNET_MODEL
    MODELS_INIT --> HNET_CAUSAL
```

**Sources:** [hnet/models/__init__.py:1-8]()

### Modules Package

The `modules` subpackage provides reusable building blocks:

```mermaid
graph TB
    subgraph "hnet/modules/"
        BLOCK_PY["block.py<br/>Block Factory"]
        DC_PY["dc.py<br/>Dynamic Chunking"]
        ISO_PY["isotropic.py<br/>Non-hierarchical Components"]
        MHA_PY["mha.py<br/>Multi-Head Attention"]
        MLP_PY["mlp.py<br/>Feed-Forward Networks"]
        ROTARY_PY["rotary.py<br/>Rotary Embeddings"]
        UTILS_PY["utils.py<br/>Utility Functions"]
        MODULES_INIT["__init__.py<br/>Package Exports"]
    end
    
    subgraph "Exported Components"
        BLOCK_CLASS["Block"]
        CAUSAL_MHA["CausalMHA"]
        SWIGLU["SwiGLU"]
        GET_SEQ_IDX["get_seq_idx"]
    end
    
    BLOCK_PY --> BLOCK_CLASS
    MHA_PY --> CAUSAL_MHA
    MLP_PY --> SWIGLU
    UTILS_PY --> GET_SEQ_IDX
    MODULES_INIT --> BLOCK_CLASS
    MODULES_INIT --> CAUSAL_MHA
    MODULES_INIT --> SWIGLU
    MODULES_INIT --> GET_SEQ_IDX
```

**Sources:** [hnet/modules/__init__.py:1-5]()

## Entry Points and Public API

The package exposes its main functionality through carefully designed entry points:

### Main Package Entry Point

The root `hnet/__init__.py` file serves as the primary entry point, exposing the most commonly used components:

```python
from hnet.models.mixer_seq import HNetForCausalLM
from hnet.modules import *
from hnet.modules.utils import *
```

This design allows users to access the main language model interface (`HNetForCausalLM`) and all module components with simple imports.

**Sources:** [hnet/__init__.py:1-3]()

### Command Line Interface

The `generate.py` script provides a command-line interface for text generation, bridging the gap between natural language prompts and the model's tensor processing:

```mermaid
graph LR
    subgraph "Natural Language Space"
        PROMPT["User Prompt<br/>(String)"]
        RESULT["Generated Text<br/>(String)"]
    end

    subgraph "generate.py Execution"
        TOKENIZER["ByteTokenizer<br/>(hnet/utils/tokenizers.py)"]
        MODEL_LOAD["HNetForCausalLM.from_pretrained<br/>(hnet/models/mixer_seq.py)"]
        GEN_LOOP["generate function<br/>(generate.py)"]
    end
    
    subgraph "Code Entity Space"
        HNET_CAUSAL["HNetForCausalLM"]
        HNET_CONFIG["HNetConfig"]
    end
    
    PROMPT --> TOKENIZER
    TOKENIZER --> GEN_LOOP
    MODEL_LOAD --> GEN_LOOP
    GEN_LOOP --> RESULT
    GEN_LOOP -.-> HNET_CAUSAL
    HNET_CAUSAL -.-> HNET_CONFIG
```

**Sources:** [hnet/__init__.py:1-3](), [hnet/utils/__init__.py:1]()

## Configuration System Structure

The configuration system is organized to support multiple model variants and architectural configurations:

| Configuration Type | File Pattern | Purpose |
|-------------------|--------------|---------|
| 1-stage models | `hnet_1stage_{L,XL}.json` | Single-stage hierarchical processing |
| 2-stage models | `hnet_2stage_{L,XL}.json` | Two-stage hierarchical processing |
| Specialized models | `hnet_2stage_XL_{chinese,code}.json` | Domain-specific variants |

### Configuration File Organization

```mermaid
graph TB
    subgraph "Configuration Files"
        subgraph "Size Variants"
            CONFIG_1L["hnet_1stage_L.json"]
            CONFIG_1XL["hnet_1stage_XL.json"]
            CONFIG_2L["hnet_2stage_L.json"]
            CONFIG_2XL["hnet_2stage_XL.json"]
        end
        
        subgraph "Specialized Variants"
            CONFIG_CN["hnet_2stage_XL_chinese.json"]
            CONFIG_CODE["hnet_2stage_XL_code.json"]
        end
    end
    
    subgraph "Configuration Classes"
        HNET_CONFIG["HNetConfig<br/>(hnet/models/config_hnet.py)"]
        ATTN_CONFIG["AttnConfig<br/>(hnet/models/config_hnet.py)"]
        SSM_CONFIG["SSMConfig<br/>(hnet/models/config_hnet.py)"]
    end
    
    CONFIG_1L --> HNET_CONFIG
    CONFIG_1XL --> HNET_CONFIG
    CONFIG_2L --> HNET_CONFIG
    CONFIG_2XL --> HNET_CONFIG
    CONFIG_CN --> HNET_CONFIG
    CONFIG_CODE --> HNET_CONFIG
    HNET_CONFIG --> ATTN_CONFIG
    HNET_CONFIG --> SSM_CONFIG
```

**Sources:** [hnet/models/__init__.py:1-5]()

## Module Dependencies

The H-Net architecture follows a clear dependency hierarchy that promotes modularity and reusability:

```mermaid
graph TD
    subgraph "High-Level Interface"
        HNET_CAUSAL["HNetForCausalLM<br/>(hnet/models/mixer_seq.py)"]
    end
    
    subgraph "Core Architecture"
        HNET_CORE["HNet<br/>(hnet/models/hnet.py)"]
        HNET_CONFIG["HNetConfig<br/>(hnet/models/config_hnet.py)"]
    end
    
    subgraph "Hierarchical Components"
        ROUTING["RoutingModule<br/>(hnet/modules/dc.py)"]
        CHUNKING["ChunkLayer/DeChunkLayer<br/>(hnet/modules/dc.py)"]
        ISOTROPIC["Isotropic<br/>(hnet/modules/isotropic.py)"]
    end
    
    subgraph "Building Blocks"
        BLOCK_FACTORY["Block Factory<br/>(hnet/modules/block.py)"]
        CAUSAL_MHA["CausalMHA<br/>(hnet/modules/mha.py)"]
        SWIGLU["SwiGLU<br/>(hnet/modules/mlp.py)"]
        ROTARY_EMB["RotaryEmbedding<br/>(hnet/modules/rotary.py)"]
    end
    
    subgraph "Utilities"
        UTILS["get_seq_idx<br/>(hnet/modules/utils.py)"]
        TOKENIZERS["ByteTokenizer<br/>(hnet/utils/tokenizers.py)"]
    end
    
    HNET_CAUSAL --> HNET_CORE
    HNET_CAUSAL --> HNET_CONFIG
    HNET_CORE --> ROUTING
    HNET_CORE --> CHUNKING
    HNET_CORE --> ISOTROPIC
    ISOTROPIC --> BLOCK_FACTORY
    BLOCK_FACTORY --> CAUSAL_MHA
    BLOCK_FACTORY --> SWIGLU
    CAUSAL_MHA --> ROTARY_EMB
    ROUTING --> UTILS
    CHUNKING --> UTILS
    HNET_CAUSAL -.-> TOKENIZERS
```

**Sources:** [hnet/__init__.py:1-3](), [hnet/models/__init__.py:1-8](), [hnet/modules/__init__.py:1-5](), [hnet/utils/__init__.py:1-3]()

## Key Design Principles

The project structure reflects several important design principles:

1. **Separation of Concerns**: Models (`hnet/models/`) and modules (`hnet/modules/`) are clearly separated, with models focusing on high-level orchestration and modules providing low-level functional blocks.
2. **Flexible Configuration**: JSON configuration files and the `HNetConfig` dataclass allow easy experimentation with different model variants (e.g., 1-stage vs 2-stage) without code changes.
3. **Progressive Disclosure**: The package hierarchy allows users to import only what they need, from the high-level `HNetForCausalLM` interface to internal building blocks like `CausalMHA`.
4. **Utility Centralization**: Common operations like parameter grouping for training (`hnet/utils/train.py`) and sequence index calculation (`hnet/modules/utils.py`) are centralized for consistency across the codebase.

**Sources:** [hnet/__init__.py:1-3](), [hnet/models/__init__.py:1-8](), [hnet/modules/__init__.py:1-5](), [hnet/utils/__init__.py:1-3]()

---

# Page: Dependencies and Setup

# Dependencies and Setup

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [pyproject.toml](pyproject.toml)

</details>



This document details the technical dependencies, installation procedures, and development environment setup for the H-Net repository. It provides comprehensive information about the required packages, build system configuration, and step-by-step installation process.

For information about the project structure and organization, see [7.1 Project Structure](). For details about configuration files and model variants, see [4. Configuration System]().

## Core Dependencies

H-Net relies on several key dependencies for deep learning, optimized operations, and specialized components. The dependency stack is designed to support efficient hierarchical sequence modeling with state-space models and attention mechanisms.

### Dependency Architecture

```mermaid
graph TB
    subgraph "Core Framework"
        ["torch>=2.5.1"]
        ["triton>=3.2.0"]
    end
    
    subgraph "Specialized Components"
        ["mamba_ssm @ git+https://github.com/state-spaces/mamba.git"]
        ["flash_attn==2.8.0.post2"]
        ["causal_conv1d @ git+https://github.com/Dao-AILab/causal-conv1d.git"]
    end
    
    subgraph "Utility Libraries"
        ["einops"]
        ["optree"]
        ["regex"]
        ["omegaconf"]
    end
    
    subgraph "H-Net Package"
        ["hnet/models/"]
        ["hnet/modules/"]
    end
    
    ["torch>=2.5.1"] --> ["hnet/models/"]
    ["torch>=2.5.1"] --> ["hnet/modules/"]
    ["triton>=3.2.0"] --> ["flash_attn==2.8.0.post2"]
    ["triton>=3.2.0"] --> ["mamba_ssm @ git+https://github.com/state-spaces/mamba.git"]
    ["mamba_ssm @ git+https://github.com/state-spaces/mamba.git"] --> ["hnet/models/"]
    ["flash_attn==2.8.0.post2"] --> ["hnet/modules/"]
    ["causal_conv1d @ git+https://github.com/Dao-AILab/causal-conv1d.git"] --> ["hnet/modules/"]
    ["einops"] --> ["hnet/modules/"]
    ["optree"] --> ["hnet/modules/"]
    ["omegaconf"] --> ["hnet/models/"]
```

Sources: [pyproject.toml:13-23]()

### Required Dependencies

| Package | Version | Purpose |
|---------|---------|---------|
| `torch` | >=2.5.1 | Core deep learning framework [pyproject.toml:14]() |
| `triton` | >=3.2.0 | GPU kernel compilation for optimized operations [pyproject.toml:15]() |
| `mamba_ssm` | git+https://github.com/state-spaces/mamba.git@a6a1dae | State space model implementations [pyproject.toml:16]() |
| `flash_attn` | 2.8.0.post2 | Memory-efficient attention mechanisms [pyproject.toml:17]() |
| `causal_conv1d` | git+https://github.com/Dao-AILab/causal-conv1d.git@e940ead | Causal convolution operations [pyproject.toml:18]() |
| `einops` | Latest | Tensor operation utilities [pyproject.toml:19]() |
| `optree` | Latest | PyTree data structure operations [pyproject.toml:20]() |
| `regex` | Latest | Regular expression support [pyproject.toml:21]() |
| `omegaconf` | Latest | Configuration management [pyproject.toml:22]() |

Sources: [pyproject.toml:13-23]()

## Installation Process

The installation process involves setting up the H-Net package and its dependencies, with special attention to building optimized components from source.

### Installation Flow

```mermaid
graph TD
    subgraph "Prerequisites"
        ["Python >=3.9"]
        ["Git"]
        ["CUDA Toolkit"]
    end
    
    subgraph "Repository Setup"
        ["git clone https://github.com/goombalab/hnet"]
        ["cd hnet"]
    end
    
    subgraph "Package Installation"
        ["pip install -e ."]
        ["Install dependencies from pyproject.toml"]
    end
    
    subgraph "Optional Optimized Components"
        ["git clone https://github.com/state-spaces/mamba"]
        ["pip install . (from mamba directory)"]
    end
    
    subgraph "Verification"
        ["Import hnet package"]
        ["Load model configurations"]
    end
    
    ["Python >=3.9"] --> ["git clone https://github.com/goombalab/hnet"]
    ["Git"] --> ["git clone https://github.com/goombalab/hnet"]
    ["git clone https://github.com/goombalab/hnet"] --> ["cd hnet"]
    ["cd hnet"] --> ["pip install -e ."]
    ["pip install -e ."] --> ["Install dependencies from pyproject.toml"]
    ["Install dependencies from pyproject.toml"] --> ["git clone https://github.com/state-spaces/mamba"]
    ["git clone https://github.com/state-spaces/mamba"] --> ["pip install . (from mamba directory)"]
    ["pip install . (from mamba directory)"] --> ["Import hnet package"]
    ["Import hnet package"] --> ["Load model configurations"]
    
    ["CUDA Toolkit"] -.-> ["pip install . (from mamba directory)"]
    ["CUDA Toolkit"] -.-> ["Install dependencies from pyproject.toml"]
```

Sources: [README.md:38-54]()

### Standard Installation

The basic installation process installs H-Net as an editable package:

```bash
git clone https://github.com/goombalab/hnet
cd hnet
pip install -e .
```

This command installs all dependencies specified in `pyproject.toml` and makes the `hnet` package available for import [README.md:41-45]().

### Optimized Mamba Installation

For optimal performance, it is strongly recommended to build the `mamba_ssm` package from the latest source [README.md:49]():

```bash
git clone https://github.com/state-spaces/mamba
cd mamba
pip install .
```

This ensures compatibility with the latest optimizations in the Mamba state space model implementation [README.md:49-54]().

## Build System Configuration

The project uses a modern Python build system based on `setuptools` with specific configurations for the H-Net package structure.

### Build System Components

```mermaid
graph TB
    subgraph "Build Configuration"
        ["pyproject.toml"]
        ["setuptools.build_meta"]
    end
    
    subgraph "Package Structure"
        ["hnet/ package"]
        ["hnet.models"]
        ["hnet.modules"]
    end
    
    subgraph "Build Requirements"
        ["setuptools>=61.0.0"]
        ["wheel"]
        ["torch (build time)"]
        ["packaging"]
        ["ninja"]
    end
    
    ["pyproject.toml"] --> ["setuptools.build_meta"]
    ["pyproject.toml"] --> ["hnet/ package"]
    ["hnet/ package"] --> ["hnet.models"]
    ["hnet/ package"] --> ["hnet.modules"]
    
    ["setuptools.build_meta"] --> ["setuptools>=61.0.0"]
    ["setuptools.build_meta"] --> ["wheel"]
    ["setuptools.build_meta"] --> ["torch (build time)"]
    ["setuptools.build_meta"] --> ["packaging"]
    ["setuptools.build_meta"] --> ["ninja"]
```

Sources: [pyproject.toml:27-40]()

### Project Metadata

The project is configured with the following metadata in `pyproject.toml`:

| Field | Value |
|-------|-------|
| Name | `hnet` [pyproject.toml:2]() |
| Version | `0.0.1` [pyproject.toml:3]() |
| Python Requirement | `>=3.9` [pyproject.toml:12]() |
| Build Backend | `setuptools.build_meta` [pyproject.toml:40]() |

### Package Discovery

The build system is configured to discover packages with specific inclusion and exclusion rules:

- **Where**: Current directory (`.`) [pyproject.toml:28]()
- **Include**: `hnet*` packages [pyproject.toml:29]()
- **Exclude**: `tests*` packages [pyproject.toml:30]()

## Development Environment Setup

For development work on H-Net, additional setup considerations ensure proper building of optimized components and compatibility with the codebase.

### Development Dependencies

The build system requires the following packages during the setup process:

| Package | Purpose |
|---------|---------|
| `setuptools>=61.0.0` | Modern build system [pyproject.toml:34]() |
| `wheel` | Package distribution format [pyproject.toml:35]() |
| `torch` | Required during build process for C++ extensions [pyproject.toml:36]() |
| `packaging` | Version and dependency management [pyproject.toml:37]() |
| `ninja` | Fast build system for compiled extensions [pyproject.toml:38]() |

### Verification Steps

After installation, verify the setup by:

1. **Import Test**: `import hnet` should succeed without errors.
2. **Configuration Loading**: Test loading model configurations from the `configs/` directory [README.md:65]().
3. **Inference Test**: Run `generate.py` with a provided config to ensure all kernels (Mamba, FlashAttention, CausalConv1d) are working [README.md:70-76]().

Sources: [README.md:25-79](), [pyproject.toml:1-41]()

---

# Page: Glossary

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [hnet/models/config_hnet.py](hnet/models/config_hnet.py)
- [hnet/models/hnet.py](hnet/models/hnet.py)
- [hnet/modules/dc.py](hnet/modules/dc.py)
- [hnet/modules/isotropic.py](hnet/modules/isotropic.py)
- [hnet/modules/mha.py](hnet/modules/mha.py)
- [hnet/modules/utils.py](hnet/modules/utils.py)

</details>



This page provides definitions and technical implementation details for terms, abbreviations, and domain-specific concepts used throughout the H-Net codebase.

## Core Concepts

### Hierarchical Sequence Modeling
H-Net implements a recursive hierarchical structure where a sequence is processed at multiple levels of granularity. Instead of a flat stack of layers, the model is organized into "stages." Each stage can contain an encoder, a sub-model (the "main network"), and a decoder.

*   **Stage**: A level in the hierarchy. `stage_idx` 0 represents the base level (e.g., byte-level). [hnet/models/hnet.py:54-55]()
*   **Innermost Stage**: The deepest level of the hierarchy that does not contain further sub-models. It consists only of a `main_network` of `Isotropic` layers. [hnet/models/hnet.py:65-67]()

### Dynamic Chunking (DC)
The mechanism for end-to-end hierarchical modeling. It allows the model to learn how to group tokens into higher-level units (chunks) dynamically based on the input content, rather than using fixed window sizes. [README.md:14-16]()

### Isotropic Components
Refers to standard, non-hierarchical sequence modeling blocks (Mamba or Attention) that maintain a constant sequence length and dimension throughout their stack. [hnet/modules/isotropic.py:45-47]()

---

## Architectural Components

### RoutingModule
The module responsible for predicting boundaries between chunks. It uses the cosine similarity between the current hidden state and the previous hidden state to determine if a new chunk should begin. [hnet/modules/dc.py:47-49]()

*   **Implementation**: It applies linear projections `q_proj_layer` and `k_proj_layer` to consecutive hidden states and calculates `boundary_prob` using `(1 - cos_sim) / 2`. [hnet/modules/dc.py:53-92]()
*   **Boundary Mask**: A boolean tensor where `True` indicates the end of a chunk. [hnet/modules/dc.py:106]()

### ChunkLayer
The transition module that reduces the sequence length. It selects the hidden states at the indices marked by the `boundary_mask` and passes them to the next stage of the hierarchy. [hnet/modules/dc.py:167-175]()

### DeChunkLayer
The module that expands the sequence length back to the original resolution. It uses an Exponential Moving Average (EMA) to spread the information from the higher-level "chunk" representation across the original token positions. [hnet/modules/dc.py:221-224]()

*   **Implementation**: It utilizes the `mamba_chunk_scan_combined` kernel from the `mamba_ssm` package to perform the expansion efficiently. [hnet/modules/dc.py:254-263]()

### HNetState
A recursive dataclass used during inference to store the state (KV caches, SSM states, and DC states) for all levels of the hierarchy. [hnet/models/hnet.py:34-40]()

---

## Code Entity Space Mapping

### Data Flow Diagram: Hierarchical Processing
The following diagram maps the natural language concept of "Hierarchical Processing" to the specific classes and functions in the `HNet` implementation.

```mermaid
graph TD
    subgraph ["HNet.forward (hnet/models/hnet.py)"]
        A["Input (B, L, D)"] --> B["encoder (Isotropic)"]
        B --> C["routing_module (RoutingModule)"]
        C --> D["chunk_layer (ChunkLayer)"]
        D --> E["main_network (HNet or Isotropic)"]
        E --> F["dechunk_layer (DeChunkLayer)"]
        F --> G["residual_func (STE Residual)"]
        G --> H["decoder (Isotropic)"]
        H --> I["Output (B, L, D)"]
    end

    subgraph ["State Management"]
        J["HNetState"] -.->|"caches"| B
        J -.->|"caches"| E
        J -.->|"caches"| H
        J -.->|"last_hidden"| C
        J -.->|"last_value"| F
    end
```
**Sources:** [hnet/models/hnet.py:34-40](), [hnet/models/hnet.py:43-110]()

### Architecture Layout Mapping
H-Net uses a specific string-based configuration format in `arch_layout` to define the sequence of blocks.

| Symbol | Code Entity | Description |
| :--- | :--- | :--- |
| `m` | `Mamba2Wrapper` | Mamba2 block with a single residual path. |
| `M` | `Mamba2Wrapper` | Mamba2 block with dual residual paths (Pre-norm). |
| `t` | `CausalMHA` | Multi-Head Attention block with a single residual path. |
| `T` | `CausalMHA` | Multi-Head Attention block with dual residual paths. |

```mermaid
graph LR
    subgraph ["Isotropic Layout Parsing (hnet/modules/isotropic.py)"]
        STR["arch_layout: 'm12t2'"] --> PARSE["re.findall"]
        PARSE --> LOOP["Loop over (arch, n_layer)"]
        LOOP --> CB["create_block (hnet/modules/block.py)"]
        CB --> BLK["Block (hnet/modules/block.py)"]
    end
```
**Sources:** [hnet/modules/isotropic.py:62-96](), [hnet/modules/block.py:14-16]()

---

## Technical Abbreviations

*   **STE (Straight-Through Estimator)**: Used in `residual_func` to allow gradients to flow through the discrete chunking decisions. [hnet/models/hnet.py:20-31]()
*   **EMA (Exponential Moving Average)**: The mathematical foundation of the `DeChunkLayer`, implemented via the Mamba scan kernel. [hnet/modules/dc.py:221-224]()
*   **MHA (Multi-Head Attention)**: Implemented using `FlashCausalSelfAttention` for efficient sequence processing. [hnet/modules/mha.py:18-19]()
*   **SSM (State Space Model)**: Refers to the Mamba architecture used as a mixer in the model blocks. [hnet/models/config_hnet.py:14-19]()
*   **RMSNorm**: Root Mean Square Layer Normalization, used as the standard normalization layer. [hnet/modules/isotropic.py:98]()

---

## Utility Functions

### `get_seq_idx`
Generates an index tensor to distinguish between different sequences within a packed batch, ensuring that states (like convolution or SSM states) do not leak across sequence boundaries.
**Sources:** [hnet/modules/utils.py:6-11]()

### `apply_optimization_params`
A helper that attaches metadata to PyTorch parameters (e.g., `lr_multiplier`). This is used to scale learning rates for different stages of the hierarchy.
**Sources:** [hnet/modules/utils.py:20-33](), [hnet/models/hnet.py:150-156]()