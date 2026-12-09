<!-- source: DeepWiki mcp.deepwiki.com · repo FlashLabs-AI-Corp/FlashLabs-Chroma · page 9 API Reference · fetched 2026-12-09 -->

# API Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [chroma/configuration_chroma.py](chroma/configuration_chroma.py)
- [chroma/modeling_chroma.py](chroma/modeling_chroma.py)
- [chroma/processing_chroma.py](chroma/processing_chroma.py)

</details>



This page provides a comprehensive reference for all public classes, methods, and functions in the FlashLabs Chroma 1.0 codebase. The API is organized into three main modules: Configuration, Model, and Processor classes.

For detailed parameter descriptions and usage examples:
- Configuration classes: see [Configuration Classes](#9.1)
- Model classes: see [Model Classes](#9.2)
- Processor classes: see [Processor Classes](#9.3)

For architectural context, see [Architecture](#3). For usage examples, see [Model Usage](#5).

---

## API Organization

The Chroma API is organized into three main Python modules located in the `chroma/` directory:

| Module | File | Purpose |
|--------|------|---------|
| Configuration | `configuration_chroma.py` | Configuration classes for all components |
| Modeling | `modeling_chroma.py` | Model implementations and core logic |
| Processing | `processing_chroma.py` | Input processing and chat template handling |

**Sources:** [chroma/configuration_chroma.py:1-199](), [chroma/modeling_chroma.py:1-882](), [chroma/processing_chroma.py:1-221]()

---

## Module Structure

```mermaid
graph TB
    subgraph "chroma Package"
        ConfigModule["configuration_chroma.py<br/>3 config classes"]
        ModelModule["modeling_chroma.py<br/>5 model classes + utilities"]
        ProcessModule["processing_chroma.py<br/>1 processor class"]
    end
    
    subgraph "External Dependencies"
        HF["transformers library<br/>PretrainedConfig<br/>PreTrainedModel<br/>GenerationMixin"]
        Qwen["Qwen2_5OmniThinkerForConditionalGeneration<br/>Qwen2_5OmniProcessor"]
        Mimi["MimiModel<br/>MimiConfig"]
    end
    
    ConfigModule --> HF
    ConfigModule --> Qwen
    ConfigModule --> Mimi
    
    ModelModule --> HF
    ModelModule --> ConfigModule
    ModelModule --> Qwen
    ModelModule --> Mimi
    
    ProcessModule --> HF
    ProcessModule --> Qwen
```

**Sources:** [chroma/configuration_chroma.py:17-23](), [chroma/modeling_chroma.py:17-33](), [chroma/processing_chroma.py:17-30]()

---

## Core Classes Overview

### Configuration Classes

The configuration system follows a hierarchical structure where `ChromaConfig` aggregates three sub-configurations:

```mermaid
classDiagram
    class PretrainedConfig {
        <<transformers>>
        +from_pretrained()
        +save_pretrained()
        +to_dict()
    }
    
    class RotaryEmbeddingConfigMixin {
        <<transformers>>
        +rope_parameters
        +standardize_rope_params()
        +validate_rope()
    }
    
    class ChromaConfig {
        +thinker_config: Qwen2_5OmniThinkerConfig
        +backbone_config: ChromaBackboneConfig
        +decoder_config: ChromaDecoderConfig
        +codec_config: MimiConfig
        +audio_num_codebooks: int = 8
        +codebook_pad_token_id: int = 2050
        +codebook_eos_token_id: int = 0
        +text_start_token_id: int = 151665
        +text_end_token_id: int = 151666
        +audio_frame_freq: int = 1920
    }
    
    class ChromaBackboneConfig {
        +audio_num_codebooks: int = 8
        +vocab_size: int = 2051
        +hidden_size: int = 2048
        +num_hidden_layers: int = 16
        +num_attention_heads: int = 32
        +rope_parameters: dict
    }
    
    class ChromaDecoderConfig {
        +audio_num_codebooks: int = 8
        +audio_embedding_dim: int = 2048
        +vocab_size: int = 2051
        +hidden_size: int = 1024
        +num_hidden_layers: int = 4
        +num_attention_heads: int = 8
        +rope_parameters: dict
    }
    
    PretrainedConfig <|-- ChromaConfig
    PretrainedConfig <|-- ChromaBackboneConfig
    PretrainedConfig <|-- ChromaDecoderConfig
    RotaryEmbeddingConfigMixin <|-- ChromaBackboneConfig
    RotaryEmbeddingConfigMixin <|-- ChromaDecoderConfig
    
    ChromaConfig *-- ChromaBackboneConfig
    ChromaConfig *-- ChromaDecoderConfig
    ChromaConfig *-- "Qwen2_5OmniThinkerConfig"
    ChromaConfig *-- "MimiConfig"
```

**Sources:** [chroma/configuration_chroma.py:28-193]()

### Model Classes

The model implementation centers around `ChromaForConditionalGeneration`, which orchestrates four specialized components:

```mermaid
classDiagram
    class PreTrainedModel {
        <<transformers>>
        +from_pretrained()
        +save_pretrained()
        +_init_weights()
    }
    
    class GenerationMixin {
        <<transformers>>
        +generate()
        +_sample()
        +_update_model_kwargs_for_generation()
    }
    
    class ChromaGenerationMixin {
        +generate()
        +_sample_stage_one()
        +_sample_stage_two()
    }
    
    class ChromaPreTrainedModel {
        +config_class = ChromaConfig
        +_init_weights()
    }
    
    class ChromaForConditionalGeneration {
        +thinker: Qwen2_5OmniThinkerForConditionalGeneration
        +backbone: ChromaBackboneForCausalLM
        +decoder: ChromaDecoderForCausalLM
        +codec_model: MimiModel
        +forward()
        +generate()
        +prepare_inputs_for_generation()
    }
    
    class ChromaBackboneForCausalLM {
        +model: ChromaLlamaModel
        +audio_embedding: ChromaAudioEmbedding
        +codebook0_head: nn.Linear
        +forward()
        +emb_audio_frames()
    }
    
    class ChromaDecoderForCausalLM {
        +model: ChromaLlamaModel
        +audio_embedding: ChromaAudioEmbedding
        +codebook_head: ChromaCodebookHead
        +projection: nn.Linear
        +forward()
        +prepare_inputs_for_generation()
    }
    
    class ChromaLlamaModel {
        +embed_tokens = Identity()
        +layers: nn.ModuleList
        +norm: RMSNorm
    }
    
    class ChromaAudioEmbedding {
        +embed_audio_tokens: nn.Embedding
        +audio_vocab_size: int
        +forward()
    }
    
    class ChromaCodebookHead {
        +num_codebooks: int
        +vocab_size: int
        +weight: nn.Parameter
        +forward()
        +get_logits()
    }
    
    PreTrainedModel <|-- ChromaPreTrainedModel
    ChromaPreTrainedModel <|-- ChromaBackboneForCausalLM
    ChromaPreTrainedModel <|-- ChromaDecoderForCausalLM
    ChromaPreTrainedModel <|-- ChromaForConditionalGeneration
    
    GenerationMixin <|-- ChromaDecoderForCausalLM
    ChromaGenerationMixin <|-- ChromaForConditionalGeneration
    
    ChromaForConditionalGeneration *-- ChromaBackboneForCausalLM
    ChromaForConditionalGeneration *-- ChromaDecoderForCausalLM
    ChromaForConditionalGeneration *-- "Qwen2_5OmniThinkerForConditionalGeneration"
    ChromaForConditionalGeneration *-- "MimiModel"
    
    ChromaBackboneForCausalLM *-- ChromaLlamaModel
    ChromaBackboneForCausalLM *-- ChromaAudioEmbedding
    
    ChromaDecoderForCausalLM *-- ChromaLlamaModel
    ChromaDecoderForCausalLM *-- ChromaAudioEmbedding
    ChromaDecoderForCausalLM *-- ChromaCodebookHead
```

**Sources:** [chroma/modeling_chroma.py:96-881]()

### Processor Classes

The processor handles multimodal input preparation:

```mermaid
classDiagram
    class Qwen2_5OmniProcessor {
        <<transformers>>
        +image_processor
        +video_processor
        +feature_extractor
        +tokenizer
        +__call__()
        +apply_chat_template()
    }
    
    class ChromaProcessor {
        +__call__()
        +load_audio()
        +apply_chat_template()
    }
    
    Qwen2_5OmniProcessor <|-- ChromaProcessor
```

**Sources:** [chroma/processing_chroma.py:111-220]()

---

## Key Data Structures

### Model Outputs

The `ChromaOutputWithPast` dataclass consolidates outputs from all components:

```mermaid
graph LR
    subgraph "ChromaOutputWithPast"
        MainOutputs["loss<br/>logits<br/>hidden_states<br/>past_key_values<br/>cache_position<br/>attention_mask"]
        
        ThinkerOutputs["thinker_loss<br/>thinker_logits<br/>thinker_past_key_values<br/>thinker_hidden_states<br/>thinker_input_ids<br/>thinker_attention_mask<br/>thinker_flag<br/>thinker_eos"]
        
        BackboneOutputs["backbone_loss<br/>backbone_logits<br/>backbone_past_key_values<br/>backbone_hidden_states"]
        
        DecoderOutputs["decoder_loss<br/>decoder_logits<br/>decoder_past_key_values<br/>decoder_hidden_states"]
    end
```

**Sources:** [chroma/modeling_chroma.py:59-94]()

### Input Processing

The processor returns a `BatchFeature` containing:

| Key | Type | Description |
|-----|------|-------------|
| `thinker_input_ids` | `torch.LongTensor` | Tokenized conversation for thinker |
| `thinker_attention_mask` | `torch.LongTensor` | Attention mask for thinker inputs |
| `thinker_input_features` | `torch.FloatTensor` | Audio features for thinker (if any) |
| `input_ids` | `torch.LongTensor` | Tokenized prompt text |
| `attention_mask` | `torch.LongTensor` | Attention mask for prompt text |
| `input_values` | `torch.FloatTensor` | Prompt audio waveform [B, 1, T] |
| `input_values_cutoffs` | `torch.LongTensor` | Audio length for each sample [B] |

**Sources:** [chroma/processing_chroma.py:133-174]()

---

## Configuration to Model Mapping

The following diagram shows how configuration classes instantiate their corresponding model components:

```mermaid
graph TB
    ChromaConfig["ChromaConfig<br/>chroma/configuration_chroma.py:128-193"]
    
    BackboneConfig["ChromaBackboneConfig<br/>chroma/configuration_chroma.py:28-75"]
    DecoderConfig["ChromaDecoderConfig<br/>chroma/configuration_chroma.py:77-126"]
    ThinkerConfig["Qwen2_5OmniThinkerConfig<br/>external"]
    CodecConfig["MimiConfig<br/>external"]
    
    ChromaMain["ChromaForConditionalGeneration<br/>chroma/modeling_chroma.py:464-873"]
    BackboneModel["ChromaBackboneForCausalLM<br/>chroma/modeling_chroma.py:151-246"]
    DecoderModel["ChromaDecoderForCausalLM<br/>chroma/modeling_chroma.py:290-462"]
    ThinkerModel["Qwen2_5OmniThinkerForConditionalGeneration<br/>external"]
    CodecModel["MimiModel<br/>external"]
    
    ChromaConfig --> BackboneConfig
    ChromaConfig --> DecoderConfig
    ChromaConfig --> ThinkerConfig
    ChromaConfig --> CodecConfig
    
    ChromaConfig -.configures.-> ChromaMain
    BackboneConfig -.configures.-> BackboneModel
    DecoderConfig -.configures.-> DecoderModel
    ThinkerConfig -.configures.-> ThinkerModel
    CodecConfig -.configures.-> CodecModel
    
    ChromaMain --> BackboneModel
    ChromaMain --> DecoderModel
    ChromaMain --> ThinkerModel
    ChromaMain --> CodecModel
```

**Sources:** [chroma/configuration_chroma.py:128-193](), [chroma/modeling_chroma.py:464-483]()

---

## Common API Patterns

### Model Instantiation

```python
from chroma import ChromaForConditionalGeneration, ChromaConfig

# From pretrained
model = ChromaForConditionalGeneration.from_pretrained("FlashLabs/chroma-1.0")

# From config
config = ChromaConfig()
model = ChromaForConditionalGeneration(config)
```

**Sources:** [chroma/modeling_chroma.py:464-487]()

### Input Processing

```python
from chroma import ChromaProcessor

processor = ChromaProcessor.from_pretrained("FlashLabs/chroma-1.0")

inputs = processor(
    conversations=[[{"role": "user", "content": "Hello"}]],
    prompt_audio=["path/to/audio.wav"],
    prompt_text=["Generate speech for this conversation"],
)
```

**Sources:** [chroma/processing_chroma.py:133-174]()

### Generation

```python
outputs = model.generate(
    **inputs,
    max_new_tokens=100,
    temperature=0.7,
    do_sample=True,
)

audio_codes = outputs  # [B, num_codebooks, seq_len]
audio_values = model.codec_model.decode(audio_codes).audio_values
```

**Sources:** [chroma/modeling_chroma.py:464-873]()

---

## Weight Tying

The audio embedding weights are tied between backbone and decoder to ensure consistency:

| Source | Target | Purpose |
|--------|--------|---------|
| `backbone.audio_embedding.embed_audio_tokens.weight` | `decoder.audio_embedding.embed_audio_tokens.weight` | Shared audio token representations |

**Sources:** [chroma/modeling_chroma.py:469-492]()

---

## Special Token IDs

The configuration defines several special token IDs used throughout the system:

| Token | Default ID | Purpose |
|-------|------------|---------|
| `codebook_pad_token_id` | 2050 | Padding token for audio codebooks |
| `codebook_eos_token_id` | 0 | End-of-sequence for audio codebooks |
| `text_start_token_id` | 151665 | Marks start of text in prompt |
| `text_end_token_id` | 151666 | Marks end of text in prompt |
| `im_end_token_id` | 151645 | End of thinker reasoning |

**Sources:** [chroma/configuration_chroma.py:144-150]()

---

## Module Exports

Each module explicitly exports its public classes via `__all__`:

### configuration_chroma.py
- `ChromaDecoderConfig`
- `ChromaBackboneConfig`
- `ChromaConfig`

### modeling_chroma.py
- `ChromaPreTrainedModel`
- `ChromaLlamaModel`
- `ChromaBackboneForCausalLM`
- `ChromaDecoderForCausalLM`
- `ChromaForConditionalGeneration`

### processing_chroma.py
- `ChromaProcessor`

**Sources:** [chroma/configuration_chroma.py:195-199](), [chroma/modeling_chroma.py:875-881](), [chroma/processing_chroma.py:220-221]()

---

