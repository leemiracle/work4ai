<!-- source: DeepWiki mcp.deepwiki.com · repo Liquid4All/liquid-audio · page 2 Core LFM2 Audio Architecture · fetched 2026-11-26 -->

# Core LFM2 Audio Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/liquid_audio/__init__.py](src/liquid_audio/__init__.py)
- [src/liquid_audio/model/lfm2_audio.py](src/liquid_audio/model/lfm2_audio.py)
- [src/liquid_audio/processor.py](src/liquid_audio/processor.py)

</details>



This document provides a comprehensive overview of the core LFM2 Audio architecture, focusing on the `LFM2AudioModel` and `LFM2AudioProcessor` components that form the foundation of the end-to-end audio foundation model. This architecture enables speech-to-speech interactions through a unified transformer-based model that processes both text and audio modalities.

For information about the Conformer encoder specifics, see [Conformer Audio Processing Pipeline](#3). For chat state management details, see [Chat State Management](#2.3). For audio conversion details, see [Audio Processor](#2.2).

## System Overview

The core LFM2 Audio architecture combines several key components into a unified model capable of processing text and audio inputs to generate speech responses. The system centers around the `LFM2AudioModel` class, which integrates a base language model backbone with specialized audio processing capabilities.

**Core Architecture Diagram**

```mermaid
graph TD
    subgraph "Input Processing"
        TextInput["Text Tokens"]
        AudioInput["Raw Audio Waveform"]
        ModalityFlag["LFMModality Flags"]
    end
    
    subgraph "LFM2AudioModel Core [src/liquid_audio/model/lfm2_audio.py]"
        LFM2Config["LFM2AudioConfig"]
        LFM2Model["LFM2AudioModel"]
        Lfm2Backbone["Lfm2Model (HuggingFace)"]
        ConformerEncoder["ConformerEncoder"]
        AudioAdapter["MLP Audio Adapter"]
        AudioEmbedding["SharedEmbedding (Audio)"]
        Depthformer["RawLMBackbone (Depthformer)"]
        DepthEmbeddings["ModuleList[SharedEmbedding]"]
    end
    
    subgraph "Generation Modes"
        Sequential["generate_sequential()"]
        Interleaved["generate_interleaved()"]
    end
    
    subgraph "Output"
        TextTokens["Text Token Stream"]
        AudioTokens["Audio Token Stream"]
    end
    
    TextInput --> LFM2Model
    AudioInput --> ConformerEncoder
    ModalityFlag --> LFM2Model
    
    LFM2Config --> LFM2Model
    LFM2Model --> Lfm2Backbone
    ConformerEncoder --> AudioAdapter
    AudioAdapter --> Lfm2Backbone
    LFM2Model --> AudioEmbedding
    LFM2Model --> Depthformer
    LFM2Model --> DepthEmbeddings
    
    LFM2Model --> Sequential
    LFM2Model --> Interleaved
    
    Sequential --> TextTokens
    Sequential --> AudioTokens
    Interleaved --> TextTokens  
    Interleaved --> AudioTokens
```

Sources: [src/liquid_audio/model/lfm2_audio.py:57-121](), [src/liquid_audio/__init__.py:1-6]()

## LFM2AudioModel Architecture

The `LFM2AudioModel` class serves as the main model implementation, inheriting from `nn.Module` and integrating multiple specialized components for multimodal processing.

### Core Components

**Component Integration Diagram**

```mermaid
graph LR
    subgraph "Audio Processing Chain"
        ConformerEnc["conformer: ConformerEncoder"]
        AudioAdapt["audio_adapter: MLP"]
        ConformerEnc --> AudioAdapt
    end
    
    subgraph "LFM2 Backbone"  
        LfmModel["lfm: Lfm2Model"]
        EmbedTokens["lfm.embed_tokens"]
        LfmModel --> EmbedTokens
    end
    
    subgraph "Audio Token Processing"
        AudioEmbed["audio_embedding: SharedEmbedding"]
        CodebookOffsets["codebook_offsets: torch.Tensor"]
        AudioLossWeights["audio_loss_weights: torch.Tensor"]
        AudioEmbed --> CodebookOffsets
        AudioEmbed --> AudioLossWeights
    end
    
    subgraph "Depthformer System"
        DepthLinear["depth_linear: nn.Linear"]
        DepthformerCore["depthformer: RawLMBackbone"]
        DepthEmbeds["depth_embeddings: ModuleList"]
        DepthLinear --> DepthformerCore
        DepthformerCore --> DepthEmbeds
    end
    
    AudioAdapt --> LfmModel
    EmbedTokens --> LfmModel
    AudioEmbed --> LfmModel
    LfmModel --> DepthLinear
```

Sources: [src/liquid_audio/model/lfm2_audio.py:67-121]()

### Configuration Structure

The model configuration is defined through `LFM2AudioConfig`, which aggregates configurations for all subsystems:

| Component | Configuration Class | Purpose |
|-----------|-------------------|---------|
| `preprocessor` | `PreprocessorConfig` | Audio preprocessing parameters [src/liquid_audio/processor.py:18-32]() |
| `encoder` | `ConformerEncoderConfig` | Conformer encoder settings |
| `lfm` | `Lfm2Config` | Base language model configuration |
| `depthformer` | `DepthformerConfig` | Hierarchical audio generation [src/liquid_audio/model/lfm2_audio.py:50-55]() |

The configuration also includes multimodal-specific parameters:

- `codebooks`: Number of audio codebooks (typically 8) [src/liquid_audio/model/lfm2_audio.py:35]()
- `tie_audio_embeddings`: Whether to tie input/output audio embeddings [src/liquid_audio/model/lfm2_audio.py:36]()
- `semantic_codebook_factor`: Weighting for semantic vs acoustic codebooks [src/liquid_audio/model/lfm2_audio.py:38]()
- `codebook_weight`: Strategy for codebook loss weighting ("log" or "linear") [src/liquid_audio/model/lfm2_audio.py:39]()
- `interleaved_n_text`: Text tokens per interleaved generation step [src/liquid_audio/model/lfm2_audio.py:41]()
- `interleaved_n_audio`: Audio tokens per interleaved generation step [src/liquid_audio/model/lfm2_audio.py:42]()

Sources: [src/liquid_audio/model/lfm2_audio.py:31-55](), [src/liquid_audio/processor.py:18-32]()

## Model Loading and Initialization

The `LFM2AudioModel` supports pretrained model loading through the `from_pretrained` class method, which handles device placement, attention implementation selection, and checkpoint loading.

**Model Loading Flow**

```mermaid
graph TD
    RepoId["repo_id: str | Path"]
    CachePath["get_model_dir()"]
    ConfigJson["config.json"]
    ModelInit["init_on_device()"]
    AttnImpl["set_attn_implementation()"]
    LoadCheckpoint["load_checkpoint_in_model()"]
    
    RepoId --> CachePath
    CachePath --> ConfigJson
    ConfigJson --> ModelInit
    ModelInit --> AttnImpl
    AttnImpl --> LoadCheckpoint
    
    subgraph "Attention Implementation Selection"
        FlashAttn["flash_attention_2"]
        SDPA["sdpa (fallback)"]
        ModuleExists["module_exists('flash_attn')"]
        ModuleExists --> FlashAttn
        ModuleExists --> SDPA
    end
    
    AttnImpl --> ModuleExists
```

Sources: [src/liquid_audio/model/lfm2_audio.py:122-156]()

## Generation Modes

The model supports two distinct generation modes, each optimized for different use cases in speech-to-speech interaction.

### Sequential Generation

The `generate_sequential` method implements traditional ASR/TTS-style processing where text and audio are generated in distinct phases:

**Sequential Generation Flow**

```mermaid
graph TD
    Prefill["_prefill()"]
    InitState["current_modality = LFMModality.TEXT"]
    Cache["cache: Lfm2HybridConvCache | None"]
    
    Prefill --> InitState
    InitState --> Cache
    
    subgraph "Generation Loop"
        LfmForward["lfm(inputs_embeds, past_key_values)"]
        TextMode["LFMModality.TEXT"]
        AudioMode["LFMModality.AUDIO_OUT"]
        TextSample["_sample_text_token()"]
        AudioSample["_sample_audio_frame()"]
        
        LfmForward --> TextMode
        LfmForward --> AudioMode
        TextMode --> TextSample
        AudioMode --> AudioSample
        
        AudioStart["token == 128 (<|audio_start|>)"]
        AudioEnd["token[0] == 2048 (EOAudio)"]
        ImEnd["token == 7 (<|im_end|>)"]
        
        TextSample --> AudioStart
        AudioSample --> AudioEnd
        TextSample --> ImEnd
    end
    
    Cache --> LfmForward
```

Sources: [src/liquid_audio/model/lfm2_audio.py:158-217]()

### Interleaved Generation

The `generate_interleaved` method enables real-time speech-to-speech interaction by alternating between text and audio generation in fixed-size chunks:

**Interleaved Generation Flow**

```mermaid
graph TD
    Prefill["_prefill()"]
    InitState["current_modality = LFMModality.TEXT<br/>modality_left = interleaved_n_text"]
    
    Prefill --> InitState
    
    subgraph "Modality Switching Logic"
        TextPhase["Text Generation Phase"]
        AudioPhase["Audio Generation Phase"]
        TextCount["modality_left = interleaved_n_text"]
        AudioCount["modality_left = interleaved_n_audio"]
        
        TextPhase --> AudioPhase
        AudioPhase --> TextPhase
        TextCount --> TextPhase
        AudioCount --> AudioPhase
        
        TextEndToken["token == 130 (<|text_end|>)"]
        CountZero["modality_left == 0"]
        
        TextPhase --> TextEndToken
        TextPhase --> CountZero
        AudioPhase --> CountZero
    end
    
    InitState --> TextPhase
```

Sources: [src/liquid_audio/model/lfm2_audio.py:218-291]()

## Audio Processing Pipeline

The model processes audio through a sophisticated pipeline that handles encoding, adaptation, and hierarchical token generation.

### Input Processing

The `_prefill` method coordinates the processing of multimodal inputs, handling text tokens, audio features, and modality flags:

**Multimodal Input Processing**

```mermaid
graph TD
    subgraph "Input Validation"
        TextShape["text.shape == (1, L_text)"]
        AudioShape["audio_in.shape == (128, L_audio)"]
        ModalityShape["modality_flag.shape == (1, L_total)"]
    end
    
    subgraph "Text Processing"
        TextTokens["text: torch.Tensor"]
        TextEmbed["lfm.embed_tokens(text[0])"]
        TextMask["modality_flag == LFMModality.TEXT"]
        TextTokens --> TextEmbed
        TextEmbed --> TextMask
    end
    
    subgraph "Audio Input Processing"
        AudioIn["audio_in: torch.Tensor"]
        AudioSplit["audio_in.mT.split(audio_in_lens.tolist())"]
        AudioPad["nn.utils.rnn.pad_sequence()"]
        ConformerEnc["conformer(padded_audio_in.mT, audio_in_lens)"]
        AudioAdapt["audio_adapter(audio_enc_concatenated)"]
        AudioMask["modality_flag == LFMModality.AUDIO_IN"]
        
        AudioIn --> AudioSplit
        AudioSplit --> AudioPad
        AudioPad --> ConformerEnc
        ConformerEnc --> AudioAdapt
        AudioAdapt --> AudioMask
    end
    
    subgraph "Audio Output Processing"
        AudioOut["audio_out: torch.Tensor"]
        OffsetTokens["audio_out + codebook_offsets"]
        AudioOutEmbed["audio_embedding(offset_audio_tokens).sum(0)"]
        AudioOutMask["modality_flag == LFMModality.AUDIO_OUT"]
        
        AudioOut --> OffsetTokens
        OffsetTokens --> AudioOutEmbed
        AudioOutEmbed --> AudioOutMask
    end
    
    subgraph "Assembly"
        InEmb["in_emb: torch.Tensor (B, L, D)"]
        TextMask --> InEmb
        AudioMask --> InEmb
        AudioOutMask --> InEmb
    end
```

Sources: [src/liquid_audio/model/lfm2_audio.py:292-358]()

### Hierarchical Audio Generation

The model uses a specialized "Depthformer" architecture for generating multi-codebook audio tokens through the `_sample_audio_frame` method:

**Depthformer Audio Generation**

```mermaid
graph TD
    LfmEmbed["embedding: torch.Tensor (lfm_dim)"]
    DepthLinear["depth_linear(embedding)"]
    Reshape["rearrange(..., '(C D) -> C D')"]
    
    LfmEmbed --> DepthLinear
    DepthLinear --> Reshape
    
    subgraph "Codebook Loop (i = 0 to codebooks-1)"
        DepthInput["depthformer_in[i] + depthformer_token"]
        DepthForward["depthformer.forward_cached()"]
        DepthLogits["depth_embeddings[i].get_logits()"]
        TokenSample["torch.multinomial() or argmax()"]
        TokenEmbed["depth_embeddings[i](next_token)"]
        
        DepthInput --> DepthForward
        DepthForward --> DepthLogits
        DepthLogits --> TokenSample
        TokenSample --> TokenEmbed
        TokenEmbed --> DepthInput
    end
    
    Reshape --> DepthInput
    TokenSample --> OutTokens["torch.cat(out_tokens)"]
```

Sources: [src/liquid_audio/model/lfm2_audio.py:378-411]()

## Audio Vocabulary and Codebook Management

The model manages audio tokens through a hierarchical codebook system with vocabulary size management and loss weighting:

| Parameter | Value | Purpose |
|-----------|-------|---------|
| `audio_vocab_size` | 2049 | Base vocabulary size (2048 + 1 EOAudio) [src/liquid_audio/model/lfm2_audio.py:58]() |
| `codebook_offsets` | `torch.arange(codebooks) * audio_vocab_size` | Offset calculation for multi-codebook tokens [src/liquid_audio/model/lfm2_audio.py:89]() |
| `audio_loss_weights` | Configurable weights | Semantic vs acoustic codebook importance [src/liquid_audio/model/lfm2_audio.py:91-100]() |

The codebook weighting system supports two strategies:
- **Log weighting**: Exponential decay from semantic to acoustic codebooks [src/liquid_audio/model/lfm2_audio.py:92-93]()
- **Linear weighting**: Uniform weighting with semantic factor boost [src/liquid_audio/model/lfm2_audio.py:94-96]()

Sources: [src/liquid_audio/model/lfm2_audio.py:58-100]()

## Integration Points

The `LFM2AudioModel` integrates with other system components through well-defined interfaces:

- **LFM2AudioProcessor**: Handles tokenization and preprocessing ([Audio Processor](#2.2)) [src/liquid_audio/processor.py:34-183]()
- **ChatState**: Manages conversational context ([Chat State Management](#2.3)) [src/liquid_audio/processor.py:184-266]()
- **ConformerEncoder**: Provides audio feature extraction ([Conformer Audio Processing Pipeline](#3)) [src/liquid_audio/model/lfm2_audio.py:73]()
- **Moshi System**: Enables real-time inference ([Moshi Inference System](#5)) [src/liquid_audio/processor.py:11-14]()

Sources: [src/liquid_audio/__init__.py:1-6](), [src/liquid_audio/processor.py:1-183]()

---

