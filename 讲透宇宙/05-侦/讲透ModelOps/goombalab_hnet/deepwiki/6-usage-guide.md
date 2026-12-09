<!-- source: DeepWiki mcp.deepwiki.com · repo goombalab/hnet · page 6 Usage Guide · fetched 2026-11-28 -->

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

