<!-- source: DeepWiki mcp.deepwiki.com · repo FlashLabs-AI-Corp/FlashLabs-Chroma · extra page Backbone Component · fetched 2026-12-09 -->

# Backbone Component

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [chroma/configuration_chroma.py](chroma/configuration_chroma.py)
- [chroma/modeling_chroma.py](chroma/modeling_chroma.py)

</details>



## Purpose and Scope

The Backbone Component is responsible for generating the first audio codebook (codebook 0) and creating intermediate multimodal representations that guide subsequent audio generation. This component processes embeddings from the Thinker and prompt audio to produce both logits for the initial codebook and hidden states that the Decoder uses to generate codebooks 1-31.

For information about the Thinker that provides input to the Backbone, see [Thinker Component](#3.1.1). For information about the Decoder that processes Backbone outputs, see [Decoder Component](#3.1.3). For the overall data flow between components, see [Data Flow and Generation Pipeline](#3.2).

---

## Architecture Overview

The Backbone Component is implemented by the `ChromaBackboneForCausalLM` class, which wraps a modified Llama3 model. It is significantly larger than the Decoder component, with 16 transformer layers and a hidden size of 2048, reflecting its role as the primary processing unit for audio generation.

```mermaid
graph TB
    subgraph "ChromaBackboneForCausalLM"
        AudioEmb["ChromaAudioEmbedding<br/>audio_embedding"]
        LlamaModel["ChromaLlamaModel<br/>model<br/>(16 layers, 2048 hidden)"]
        Codebook0Head["nn.Linear<br/>codebook0_head<br/>(2048 → 2051)"]
    end
    
    subgraph "Inputs"
        InputEmbeds["input_embeddings<br/>[B, seq_len, 2048]<br/>from Thinker + prompt audio"]
        Labels["labels (optional)<br/>[B, seq_len]<br/>ground truth codebook 0"]
    end
    
    subgraph "Outputs"
        Logits["logits<br/>[B, seq_len, 2051]<br/>codebook 0 predictions"]
        HiddenStates["hidden_states<br/>[B, seq_len, 2048]<br/>for Decoder input"]
        Loss["loss (optional)<br/>cross-entropy"]
    end
    
    InputEmbeds --> LlamaModel
    Labels -.-> Loss
    LlamaModel --> Codebook0Head
    LlamaModel --> HiddenStates
    Codebook0Head --> Logits
    Logits -.-> Loss
    
    AudioEmb -.used by parent.-> InputEmbeds
```

**Sources:**
- [chroma/modeling_chroma.py:151-246]()
- [chroma/configuration_chroma.py:28-75]()

---

## Configuration

The Backbone is configured via `ChromaBackboneConfig`, which inherits from both `PretrainedConfig` and `RotaryEmbeddingConfigMixin` to support Rotary Position Embeddings (RoPE).

### Key Configuration Parameters

| Parameter | Default Value | Description |
|-----------|---------------|-------------|
| `hidden_size` | 2048 | Hidden dimension size |
| `num_hidden_layers` | 16 | Number of transformer layers |
| `num_attention_heads` | 32 | Number of attention heads |
| `num_key_value_heads` | 8 | Number of key-value heads (GQA) |
| `intermediate_size` | 8192 | FFN intermediate size |
| `vocab_size` | 2051 | Codebook vocabulary size (2048 + special tokens) |
| `audio_num_codebooks` | 8 (configurable to 32) | Total number of audio codebooks |
| `max_position_embeddings` | 2048 | Maximum sequence length |
| `rope_theta` | 500000.0 | RoPE base frequency (unusually high) |
| `hidden_act` | "silu" | Activation function |
| `head_dim` | 64 | Dimension per attention head |

### RoPE Configuration

The Backbone uses an unusually high `rope_theta` of 500000.0 (compared to typical values of 10000.0), which extends the effective context window for handling longer audio sequences.

**Sources:**
- [chroma/configuration_chroma.py:28-75]()
- [README.md:29-33]()

---

## Model Structure

### ChromaBackboneForCausalLM Class Hierarchy

```mermaid
classDiagram
    class PreTrainedModel {
        <<transformers>>
        +from_pretrained()
        +save_pretrained()
        +_init_weights()
    }
    
    class ChromaPreTrainedModel {
        +config_class: ChromaConfig
        +_init_weights()
    }
    
    class ChromaBackboneForCausalLM {
        +model: ChromaLlamaModel
        +audio_embedding: ChromaAudioEmbedding
        +codebook0_head: nn.Linear
        +forward()
        +emb_audio_frames()
        +loss_fn()
    }
    
    class ChromaLlamaModel {
        +layers: List~LlamaDecoderLayer~
        +norm: LlamaRMSNorm
        +embed_tokens: nn.Identity
    }
    
    class LlamaModel {
        <<transformers>>
        +layers
        +norm
        +embed_tokens
    }
    
    PreTrainedModel <|-- ChromaPreTrainedModel
    ChromaPreTrainedModel <|-- ChromaBackboneForCausalLM
    LlamaModel <|-- ChromaLlamaModel
    
    ChromaBackboneForCausalLM *-- ChromaLlamaModel
    ChromaBackboneForCausalLM *-- ChromaAudioEmbedding
```

**Sources:**
- [chroma/modeling_chroma.py:106-126]()
- [chroma/modeling_chroma.py:151-167]()
- [chroma/modeling_chroma.py:96-104]()

---

## Audio Embedding System

The Backbone uses a specialized `ChromaAudioEmbedding` module that implements an offset-based embedding strategy for multi-codebook audio tokens. This embedding system is shared with the Decoder through weight tying.

### ChromaAudioEmbedding Architecture

```mermaid
graph LR
    subgraph "Input"
        InputIDs["input_ids<br/>[B, num_codebooks]<br/>e.g., [512, 1024, 300, ...]"]
    end
    
    subgraph "ChromaAudioEmbedding"
        Offset["Offset Calculation<br/>codebook_i + i * vocab_size"]
        EmbedTable["embed_audio_tokens<br/>nn.Embedding<br/>(num_codebooks * vocab_size, 2048)"]
    end
    
    subgraph "Output"
        Embeddings["embeddings<br/>[B, num_codebooks, 2048]"]
    end
    
    InputIDs --> Offset
    Offset --> EmbedTable
    EmbedTable --> Embeddings
```

The offset strategy ensures that each codebook has its own dedicated embedding space within a single embedding table. For example:
- Codebook 0: tokens 0-2050
- Codebook 1: tokens 2051-4101
- Codebook 2: tokens 4102-6152
- etc.

### emb_audio_frames Method

The `emb_audio_frames` method converts audio frame tokens to embeddings and optionally sums across codebooks:

```mermaid
graph TB
    Input["audio_frames<br/>[..., codebook_num]"]
    MaskFill["Mask -100 to 0<br/>masked_fill"]
    AudioEmb["ChromaAudioEmbedding<br/>forward"]
    CheckAddFrame{"add_frame?"}
    Sum["Sum across codebooks<br/>sum(dim=-2)"]
    Output1["[..., codebook_num, 2048]"]
    Output2["[..., 2048]"]
    
    Input --> MaskFill
    MaskFill --> AudioEmb
    AudioEmb --> CheckAddFrame
    CheckAddFrame -->|Yes| Sum
    CheckAddFrame -->|No| Output1
    Sum --> Output2
```

**Sources:**
- [chroma/modeling_chroma.py:128-148]()
- [chroma/modeling_chroma.py:169-178]()

---

## Forward Pass

The Backbone's forward pass processes input embeddings through the transformer layers and produces both logits for codebook 0 prediction and hidden states for the Decoder.

### Forward Pass Flow

```mermaid
sequenceDiagram
    participant Caller as ChromaForConditionalGeneration
    participant Backbone as ChromaBackboneForCausalLM
    participant Model as ChromaLlamaModel
    participant Head as codebook0_head
    
    Caller->>Backbone: forward(input_embeddings, labels, ...)
    Note over Backbone: input_embeddings: [B, seq_len, 2048]
    
    Backbone->>Model: forward(inputs_embeds=input_embeddings)
    Note over Model: 16 Llama layers + RMSNorm
    Model-->>Backbone: BaseModelOutputWithPast
    Note over Backbone: last_hidden_state: [B, seq_len, 2048]
    
    Backbone->>Head: codebook0_head(last_hidden_state)
    Head-->>Backbone: logits: [B, seq_len, 2051]
    
    alt labels provided
        Backbone->>Backbone: loss_fn(logits, labels)
        Note over Backbone: Cross-entropy loss
    end
    
    Backbone-->>Caller: CausalLMOutputWithPast
    Note over Caller: logits, hidden_states, loss
```

### Loss Function

The Backbone uses a standard causal language modeling loss with label shifting:

1. Pad labels with `ignore_index` (-100) on the right
2. Shift labels left by 1 position
3. Flatten logits and labels
4. Compute cross-entropy loss with `ignore_index=-100`

This ensures that position `i` in logits predicts position `i+1` in labels.

**Sources:**
- [chroma/modeling_chroma.py:197-245]()
- [chroma/modeling_chroma.py:180-195]()

---

## Integration with Other Components

### Input Sources

The Backbone receives `input_embeddings` from multiple sources:

```mermaid
graph TB
    subgraph "Generation First Step"
        PromptText["Prompt Text Embeddings<br/>from thinker.model.embed_tokens"]
        PromptAudio["Prompt Audio Embeddings<br/>from backbone.emb_audio_frames<br/>(encoded via Mimi Codec)"]
        ThinkerHidden["Thinker Hidden States<br/>from thinker forward pass"]
    end
    
    subgraph "Generation Subsequent Steps"
        PrevFrame["Previous Audio Frame<br/>from backbone.emb_audio_frames"]
        ThinkerNext["Thinker Next Token<br/>if thinker_flag=True"]
    end
    
    Concat1["Concatenate"]
    Concat2["Concatenate"]
    
    PromptText --> Concat1
    PromptAudio --> Concat1
    ThinkerHidden --> Concat1
    
    PrevFrame --> Concat2
    ThinkerNext --> Concat2
    
    Concat1 --> InputEmbeds["input_embeddings<br/>[B, seq_len, 2048]"]
    Concat2 --> InputEmbeds
    
    InputEmbeds --> Backbone["ChromaBackboneForCausalLM<br/>forward()"]
```

### Output Consumers

The Backbone produces outputs consumed by multiple components:

| Output | Shape | Consumer | Usage |
|--------|-------|----------|-------|
| `logits` | `[B, seq_len, 2051]` | Sampling logic | Sample codebook 0 token |
| `hidden_states[-1]` | `[B, seq_len, 2048]` | ChromaDecoderForCausalLM | Input for generating codebooks 1-31 |
| `past_key_values` | Cache structure | Next iteration | KV cache for efficient generation |
| `loss` | Scalar | Training loop | Backpropagation |

**Sources:**
- [chroma/modeling_chroma.py:501-653]()
- [chroma/modeling_chroma.py:683-744]()

---

## Weight Tying with Decoder

The Backbone's `audio_embedding` is weight-tied with the Decoder's `audio_embedding`, ensuring consistent audio token representations across both components. This is managed by the parent `ChromaForConditionalGeneration` class.

```mermaid
graph LR
    subgraph "ChromaForConditionalGeneration"
        TieWeights["_tie_weights()"]
    end
    
    subgraph "backbone"
        BackboneEmbed["audio_embedding<br/>embed_audio_tokens<br/>[num_codebooks * vocab_size, 2048]"]
    end
    
    subgraph "decoder"
        DecoderEmbed["audio_embedding<br/>embed_audio_tokens<br/>[num_codebooks * vocab_size, 2048]"]
    end
    
    TieWeights -.ties.-> BackboneEmbed
    TieWeights -.ties.-> DecoderEmbed
    BackboneEmbed <-.shared weights.-> DecoderEmbed
```

The weight tying is defined in `_tied_weights_keys`:
```
"backbone.audio_embedding.embed_audio_tokens.weight": 
"decoder.audio_embedding.embed_audio_tokens.weight"
```

**Sources:**
- [chroma/modeling_chroma.py:469-492]()
- [chroma/modeling_chroma.py:161-165]()
- [chroma/modeling_chroma.py:307-311]()

---

## Key Implementation Details

### ChromaLlamaModel Modification

The Backbone uses `ChromaLlamaModel`, a modified version of Llama that replaces the token embedding layer with an `nn.Identity()`. This is because embeddings are provided externally (from audio frames or thinker outputs) rather than being looked up from token IDs.

**Sources:**
- [chroma/modeling_chroma.py:96-104]()

### Caching Support

The Backbone supports KV caching for efficient autoregressive generation through the `use_cache` parameter and `past_key_values` handling. The `cache_position` parameter tracks the current position in the sequence for proper cache indexing.

**Sources:**
- [chroma/modeling_chroma.py:197-245]()
- [chroma/configuration_chroma.py:44]()

### Flash Attention Support

The class is marked with `_supports_flash_attn_2 = True`, indicating compatibility with Flash Attention 2 for improved memory efficiency and speed during inference.

**Sources:**
- [chroma/modeling_chroma.py:153]()

---

