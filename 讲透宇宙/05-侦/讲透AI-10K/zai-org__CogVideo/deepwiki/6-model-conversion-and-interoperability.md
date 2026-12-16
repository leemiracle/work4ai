<!-- source: DeepWiki mcp.deepwiki.com · repo zai-org/CogVideo · page 6 Model Conversion and Interoperability · fetched 2026-11-19 -->

# Model Conversion and Interoperability

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README_ja.md](README_ja.md)
- [tools/convert_weight_sat2hf.py](tools/convert_weight_sat2hf.py)

</details>



This document covers the conversion of CogVideoX models between different frameworks and formats, specifically between the SAT (SwissArmyTransformer) and Diffusers frameworks. It includes weight conversion utilities, LoRA adapter export/import, and cross-framework compatibility considerations.

For information about using models within each framework, see [Diffusers Framework](#5.1) and [SAT Framework](#5.2).

## Conversion Ecosystem Overview

CogVideoX supports two primary frameworks with different use cases and advantages. The conversion system enables models trained or fine-tuned in one framework to be used in the other.

```mermaid
graph TB
    subgraph "SAT Framework"
        SAT_WEIGHTS["SAT Model Weights<br/>mp_rank_00_model_states.pt"]
        SAT_LORA["SAT LoRA Adapters<br/>Training Outputs"]
        SAT_CONFIG["SAT Configuration<br/>YAML Files"]
    end
    
    subgraph "Conversion Tools"
        CONVERT_SCRIPT["convert_weight_sat2hf.py"]
        LORA_EXPORT["export_sat_lora_weight.py"]
        LORA_LOAD["load_cogvideox_lora.py"]
    end
    
    subgraph "Diffusers Framework"  
        HF_MODELS["HuggingFace Models<br/>CogVideoXPipeline"]
        HF_LORA["Diffusers LoRA Adapters<br/>PEFT Compatible"]
        HF_SAFETENSORS["SafeTensors Format<br/>model.safetensors"]
    end
    
    subgraph "Supported Models"
        MODEL_2B["CogVideoX-2B"]
        MODEL_5B["CogVideoX-5B"]
        MODEL_I2V["CogVideoX-5B-I2V"]
        MODEL_15["CogVideoX1.5-5B"]
    end
    
    SAT_WEIGHTS --> CONVERT_SCRIPT
    SAT_LORA --> LORA_EXPORT
    CONVERT_SCRIPT --> HF_MODELS
    LORA_EXPORT --> HF_LORA
    HF_LORA --> LORA_LOAD
    
    MODEL_2B --> CONVERT_SCRIPT
    MODEL_5B --> CONVERT_SCRIPT
    MODEL_I2V --> CONVERT_SCRIPT
    MODEL_15 --> CONVERT_SCRIPT
```

**Sources:** [tools/convert_weight_sat2hf.py:1-12](), [README_ja.md:371-376]()

## SAT to Diffusers Weight Conversion

The primary conversion tool transforms SAT checkpoint files into HuggingFace Diffusers format, handling both transformer and VAE components with model-specific parameter mappings.

### Conversion Process Architecture

```mermaid
graph TD
    subgraph "Input Processing"
        SAT_CHECKPOINT["SAT Checkpoint<br/>torch.load()"]
        STATE_DICT["get_state_dict()<br/>Extract nested state"]
        ARGS_PARSER["ArgumentParser<br/>Model Configuration"]
    end
    
    subgraph "Component Conversion"
        TRANSFORMER_CONV["convert_transformer()<br/>CogVideoXTransformer3DModel"]
        VAE_CONV["convert_vae()<br/>AutoencoderKLCogVideoX"]
        TEXT_ENCODER["T5EncoderModel<br/>google/t5-v1_1-xxl"]
    end
    
    subgraph "Key Remapping"
        TRANSFORMER_KEYS["TRANSFORMER_KEYS_RENAME_DICT<br/>Layer name mappings"]
        SPECIAL_KEYS["TRANSFORMER_SPECIAL_KEYS_REMAP<br/>Special handlers"]
        VAE_KEYS["VAE_KEYS_RENAME_DICT<br/>VAE layer mappings"]
    end
    
    subgraph "Output Generation"
        PIPELINE_ASSEMBLY["Pipeline Assembly<br/>CogVideoXPipeline or<br/>CogVideoXImageToVideoPipeline"]
        SAFETENSORS_SAVE["save_pretrained()<br/>SafeTensors format"]
    end
    
    SAT_CHECKPOINT --> STATE_DICT
    STATE_DICT --> TRANSFORMER_CONV
    STATE_DICT --> VAE_CONV
    ARGS_PARSER --> TRANSFORMER_CONV
    ARGS_PARSER --> VAE_CONV
    
    TRANSFORMER_KEYS --> TRANSFORMER_CONV
    SPECIAL_KEYS --> TRANSFORMER_CONV
    VAE_KEYS --> VAE_CONV
    
    TRANSFORMER_CONV --> PIPELINE_ASSEMBLY
    VAE_CONV --> PIPELINE_ASSEMBLY
    TEXT_ENCODER --> PIPELINE_ASSEMBLY
    PIPELINE_ASSEMBLY --> SAFETENSORS_SAVE
```

**Sources:** [tools/convert_weight_sat2hf.py:153-191](), [tools/convert_weight_sat2hf.py:194-215]()

### Key Remapping System

The conversion process uses structured dictionaries to map SAT layer names to Diffusers equivalents:

| SAT Layer Name | Diffusers Equivalent | Handler Function |
|---|---|---|
| `transformer.final_layernorm` | `norm_final` | Direct rename |
| `attention` | `attn1` | Direct rename |
| `query_key_value` | `to_q`, `to_k`, `to_v` | `reassign_query_key_value_inplace()` |
| `adaln_layer.adaLN_modulations` | `norm1.linear`, `norm2.linear` | `reassign_adaln_norm_inplace()` |
| `mixins.patch_embed` | `patch_embed` | Direct rename |

**Sources:** [tools/convert_weight_sat2hf.py:83-103](), [tools/convert_weight_sat2hf.py:105-114]()

### Model Version Support

The conversion script supports multiple CogVideoX variants with version-specific parameters:

```mermaid
graph LR
    subgraph "Model Variants"
        V2B["CogVideoX-2B<br/>30 layers, 30 heads<br/>No RoPE"]
        V5B["CogVideoX-5B<br/>42 layers, 48 heads<br/>RoPE enabled"]
        VI2V["CogVideoX-5B-I2V<br/>32 input channels<br/>Learned pos embed"]
        V15["CogVideoX1.5-5B<br/>Patch size 2x2x2<br/>Higher resolution"]
    end
    
    subgraph "Version Parameters"
        V10_PARAMS["Version 1.0<br/>patch_size_t: None<br/>sample_frames: 49"]
        V15_PARAMS["Version 1.5<br/>patch_size_t: 2<br/>sample_frames: 81"]
    end
    
    V2B --> V10_PARAMS
    V5B --> V10_PARAMS
    VI2V --> V10_PARAMS
    V15 --> V15_PARAMS
```

**Sources:** [tools/convert_weight_sat2hf.py:218-243](), [tools/convert_weight_sat2hf.py:290-322]()

## LoRA Weight Export and Import

The system provides utilities for converting LoRA adapters between frameworks, enabling fine-tuned models to be shared across different inference environments.

### LoRA Conversion Pipeline

```mermaid
graph TB
    subgraph "SAT LoRA Training"
        SAT_TRAINING["SAT Fine-tuning<br/>LoRA Adapters"]
        SAT_CHECKPOINT["SAT LoRA Checkpoint<br/>checkpoint-*/"]
    end
    
    subgraph "Export Process"
        EXPORT_TOOL["export_sat_lora_weight.py<br/>Extract LoRA weights"]
        ADAPTER_FORMAT["Diffusers Adapter Format<br/>PEFT compatible"]
    end
    
    subgraph "Diffusers Integration"
        LOAD_TOOL["load_cogvideox_lora.py<br/>Load LoRA adapters"]
        PIPELINE_LOAD["pipeline.load_lora_weights()<br/>Runtime loading"]
        INFERENCE["Diffusers Inference<br/>With LoRA adapters"]
    end
    
    SAT_TRAINING --> SAT_CHECKPOINT
    SAT_CHECKPOINT --> EXPORT_TOOL
    EXPORT_TOOL --> ADAPTER_FORMAT
    ADAPTER_FORMAT --> LOAD_TOOL
    LOAD_TOOL --> PIPELINE_LOAD
    PIPELINE_LOAD --> INFERENCE
```

**Sources:** [README_ja.md:373-376](), [tools/export_sat_lora_weight.py](), [tools/load_cogvideox_lora.py]()

## Format Compatibility Matrix

Different model formats have specific compatibility requirements and precision considerations:

| Framework | Precision | Memory Usage | Quantization Support | Checkpoint Format |
|---|---|---|---|---|
| SAT | BF16/FP16 | Higher | Limited | `.pt` files |
| Diffusers | BF16/FP16/FP8/INT8 | Optimized | Full support | SafeTensors |
| Converted | Preserves original | Optimized loading | Inherited from Diffusers | SafeTensors |

### Precision Handling

The conversion process maintains model-specific precision requirements:

- **CogVideoX-2B**: Trained in FP16, conversion preserves this
- **CogVideoX-5B**: Trained in BF16, conversion preserves this  
- **VAE Components**: Always kept in FP32 for quality preservation
- **Text Encoder**: Optional precision casting via `--typecast_text_encoder`

**Sources:** [tools/convert_weight_sat2hf.py:332-350](), [tools/convert_weight_sat2hf.py:358-363]()

## Conversion Command Examples

The conversion script provides extensive command-line options for different model types and requirements:

### Basic Conversion Commands

```bash
# CogVideoX-2B conversion
python tools/convert_weight_sat2hf.py \
    --transformer_ckpt_path /path/to/sat/checkpoint.pt \
    --output_path /path/to/diffusers/model \
    --num_layers 30 \
    --num_attention_heads 30 \
    --scaling_factor 1.15258426 \
    --fp16

# CogVideoX-5B conversion  
python tools/convert_weight_sat2hf.py \
    --transformer_ckpt_path /path/to/sat/checkpoint.pt \
    --output_path /path/to/diffusers/model \
    --num_layers 42 \
    --num_attention_heads 48 \
    --use_rotary_positional_embeddings \
    --scaling_factor 0.7 \
    --bf16
```

**Sources:** [tools/convert_weight_sat2hf.py:246-323]()

## Pipeline Assembly and Validation

The conversion process creates complete Diffusers pipelines with all required components:

```mermaid
graph TB
    subgraph "Component Assembly"
        TOKENIZER["T5Tokenizer<br/>model_max_length=226"]
        TEXT_ENC["T5EncoderModel<br/>google/t5-v1_1-xxl"]
        SCHEDULER["CogVideoXDDIMScheduler<br/>snr_shift_scale config"]
        TRANSFORMER["Converted Transformer"]
        VAE["Converted VAE"]
    end
    
    subgraph "Pipeline Selection"
        I2V_CHECK{"i2v flag?"}
        T2V_PIPELINE["CogVideoXPipeline<br/>Text-to-Video"]
        I2V_PIPELINE["CogVideoXImageToVideoPipeline<br/>Image-to-Video"]
    end
    
    subgraph "Output Format"
        SAFETENSORS["SafeTensors Sharding<br/>max_shard_size=5GB"]
        HF_REPO["HuggingFace Repository<br/>Optional push_to_hub"]
    end
    
    TOKENIZER --> I2V_CHECK
    TEXT_ENC --> I2V_CHECK
    SCHEDULER --> I2V_CHECK
    TRANSFORMER --> I2V_CHECK
    VAE --> I2V_CHECK
    
    I2V_CHECK -->|False| T2V_PIPELINE
    I2V_CHECK -->|True| I2V_PIPELINE
    
    T2V_PIPELINE --> SAFETENSORS
    I2V_PIPELINE --> SAFETENSORS
    SAFETENSORS --> HF_REPO
```

**Sources:** [tools/convert_weight_sat2hf.py:352-403](), [tools/convert_weight_sat2hf.py:379-390]()

---

