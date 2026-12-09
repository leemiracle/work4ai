<!-- source: DeepWiki mcp.deepwiki.com · repo goombalab/hnet · page 2 Getting Started · fetched 2026-11-28 -->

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

