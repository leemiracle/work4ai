<!-- source: DeepWiki mcp.deepwiki.com · repo 2noise/ChatTTS · page 2 Core Architecture · fetched 2026-11-19 -->

# Core Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ChatTTS/config/config.py](ChatTTS/config/config.py)
- [ChatTTS/core.py](ChatTTS/core.py)

</details>



This document outlines the core architecture of ChatTTS, explaining the high-level components and their interactions. It focuses on the central orchestration system, component relationships, and the text-to-speech pipeline flow. For details on the complete text-to-speech process, see [Text-to-Speech Pipeline](#2.1). For information about the configuration system, see [Configuration System](#2.2).

## Central Orchestration System

ChatTTS is built around a central orchestrator class called `Chat` that manages all components and coordinates the text-to-speech process. This class serves as the primary entry point for using the system and exposes methods for model loading, text refinement, and audio generation.

```mermaid
classDiagram
    class Chat {
        +Config config
        +Normalizer normalizer
        +GPT.Context context
        +load()
        +infer()
        +_refine_text()
        +_infer_code()
        +_decode_to_wavs()
    }
    
    class Config {
        +Path path
        +Decoder decoder
        +DVAE dvae
        +GPT gpt
        +Embed embed
        +Vocos vocos
    }
    
    class Normalizer {
        +normalize text
    }
    
    class GPT {
        +generate()
    }
    
    class DVAE {
        +encode()
        +decode()
    }
    
    class Vocos {
        +decode()
    }
    
    class Speaker {
        +sample_random()
        +encode_prompt()
    }
    
    class Tokenizer {
        +encode()
        +decode()
    }
    
    Chat *-- Config : contains
    Chat *-- Normalizer : contains
    Chat *-- GPT : loads
    Chat *-- DVAE : loads
    Chat *-- Vocos : loads
    Chat *-- Speaker : loads
    Chat *-- Tokenizer : loads
```

Sources: [ChatTTS/core.py:31-183](). The `Chat` class is defined in `core.py` and initializes the configuration, normalizer, and context in its constructor.

## Core Components

ChatTTS consists of several core components that work together to transform text into speech:

1. **Normalizer**: Cleans and standardizes input text
2. **GPT Model**: Handles text refinement and generates audio codes
3. **DVAE (Discrete Variational Autoencoder)**: Transforms audio codes into mel spectrograms
4. **Vocos**: Converts mel spectrograms into waveforms
5. **Speaker**: Provides voice characteristics and embeddings
6. **Tokenizer**: Handles text tokenization and decoding
7. **Configuration**: Manages model settings and paths

```mermaid
graph TD
    subgraph "Text Processing"
        Input["Text Input"] --> Normalizer
        Normalizer --> Tokenizer
        Tokenizer --> GPTRefine["GPT (Text Refinement)"]
    end
    
    subgraph "Audio Generation"
        GPTRefine --> GPTCode["GPT (Code Generation)"]
        Speaker --> |"Voice characteristics"| GPTCode
        GPTCode --> |"Audio codes"| DVAE
        DVAE --> |"Mel spectrogram"| Vocos
        Vocos --> |"Audio waveform"| Output["Audio Output"]
    end
```

Sources: [ChatTTS/core.py:207-268](), [ChatTTS/core.py:384-502]() - The inference pipeline is primarily implemented in the `infer` and `_infer` methods.

## Model Loading and Initialization

ChatTTS features a flexible model loading system that can obtain models from various sources (Hugging Face, local storage, or custom paths) and verifies their integrity using SHA256 checksums.

```mermaid
flowchart TD
    Start["load() called"] --> DownloadModels["download_models()"]
    DownloadModels --> Source{"Source type?"}
    
    Source -->|"huggingface"| HF["Download from Hugging Face Hub"]
    Source -->|"local"| Local["Check local assets"]
    Source -->|"custom"| Custom["Load from custom path"]
    
    HF & Local & Custom --> Verify["Verify checksums"]
    
    Verify --> Valid{"Valid?"}
    Valid -->|"No"| Error["Log error and return false"]
    Valid -->|"Yes"| LoadPath["Build paths for model files"]
    
    LoadPath --> LoadModels["_load() method"]
    
    LoadModels --> LoadVocos["Load Vocos"]
    LoadModels --> LoadDVAE["Load DVAE"]
    LoadModels --> LoadEmbed["Load Embed"]
    LoadModels --> LoadGPT["Load GPT"]
    LoadModels --> LoadTokenizer["Load Tokenizer"]
    LoadModels --> LoadDecoder["Load Decoder"]
    
    LoadVocos & LoadDVAE & LoadEmbed & LoadGPT & LoadTokenizer & LoadDecoder --> HasLoaded["Return has_loaded()"]
```

Sources: [ChatTTS/core.py:49-63](), [ChatTTS/core.py:65-134](), [ChatTTS/core.py:136-162](), [ChatTTS/core.py:274-382]() - The model loading process is implemented in the `has_loaded`, `download_models`, `load`, and `_load` methods.

## Inference Pipeline

The inference pipeline consists of three main stages:

1. **Text Refinement**: Optional refinement of input text for better quality
2. **Audio Code Generation**: Generation of discrete audio tokens
3. **Audio Decoding**: Conversion of audio tokens to waveform

### Text Refinement

```mermaid
flowchart LR
    Input["Input text"] --> Normalize["Normalizer"]
    Normalize --> TokenizeText["Tokenizer.encode()"]
    TokenizeText --> GPTRefine["GPT.generate() with infer_text=True"]
    GPTRefine --> TokenizerDecode["Tokenizer.decode()"]
    TokenizerDecode --> Refined["Refined text"]
```

Sources: [ChatTTS/core.py:662-749]() - The text refinement process is implemented in the `_refine_text` method.

### Audio Code Generation

```mermaid
flowchart LR
    Input["Input text/Refined text"] --> Encode["Tokenizer.encode()"]
    Encode --> ApplySpeaker["Speaker.apply()"]
    ApplySpeaker --> GPTGenerate["GPT.generate() with infer_text=False"]
    GPTGenerate --> AudioCodes["Audio codes"]
```

Sources: [ChatTTS/core.py:539-660]() - The audio code generation process is implemented in the `_infer_code` method.

### Audio Decoding

```mermaid
flowchart LR
    AudioCodes["Audio codes"] --> DecoderDVAE["Decoder/DVAE"]
    DecoderDVAE --> |"Mel spectrogram"| VocosDecode["Vocos.decode()"]
    VocosDecode --> Waveform["Audio waveform"]
```

Sources: [ChatTTS/core.py:510-537]() - The audio decoding process is implemented in the `_decode_to_wavs` and `_vocos_decode` methods.

## Configuration Hierarchy

ChatTTS uses a hierarchical configuration system based on Python dataclasses. This provides a structured way to configure all aspects of the system.

```mermaid
classDiagram
    class Config {
        +Path path
        +Decoder decoder
        +DVAE dvae
        +GPT gpt
        +Embed embed
        +Vocos vocos
        +str spk_stat
    }
    
    class Path {
        +str vocos_ckpt_path
        +str dvae_ckpt_path
        +str gpt_ckpt_path
        +str decoder_ckpt_path
        +str tokenizer_path
        +str embed_path
    }
    
    class Decoder {
        +int idim
        +int odim
        +int hidden
        +int n_layer
        +int bn_dim
    }
    
    class DVAE {
        +Decoder encoder
        +Decoder decoder
        +VQ vq
    }
    
    class VQ {
        +int dim
        +tuple levels
        +int G
        +int R
    }
    
    class GPT {
        +int hidden_size
        +int intermediate_size
        +int num_attention_heads
        +int num_hidden_layers
        +bool use_cache
        +int max_position_embeddings
        +int spk_emb_dim
        +bool spk_KL
        +int num_audio_tokens
        +int num_text_tokens
        +int num_vq
    }
    
    class Embed {
        +int hidden_size
        +int num_audio_tokens
        +int num_text_tokens
        +int num_vq
    }
    
    class Vocos {
        +FeatureExtractor feature_extractor
        +Backbone backbone
        +FourierHead head
    }
    
    Config *-- Path
    Config *-- Decoder
    Config *-- DVAE
    Config *-- GPT
    Config *-- Embed
    Config *-- Vocos
    DVAE *-- VQ
    DVAE *-- Decoder
    Vocos *-- FeatureExtractor
    Vocos *-- Backbone
    Vocos *-- FourierHead
```

Sources: [ChatTTS/config/config.py:1-134]() - The configuration classes are defined in `config.py` using Python dataclasses.

## Parameter Classes for Inference

The `Chat` class uses specialized parameter dataclasses to configure the text refinement and audio code generation processes:

| Parameter Class | Purpose | Key Parameters |
|----------------|---------|----------------|
| `RefineTextParams` | Configure text refinement | `prompt`, `temperature`, `top_P`, `top_K`, `repetition_penalty`, `max_new_token` |
| `InferCodeParams` | Configure audio code generation | All from `RefineTextParams` plus `spk_emb`, `spk_smp`, `txt_smp`, `stream_batch`, `stream_speed` |

Sources: [ChatTTS/core.py:181-206]() - The parameter dataclasses are defined within the `Chat` class.

## Streaming Capabilities

ChatTTS supports streaming audio generation, allowing for real-time audio output before the full generation is complete:

```mermaid
flowchart TD
    Start["infer(stream=True)"] --> SplitText["Split text into batches"]
    SplitText --> GenerateFirstBatch["Generate first batch"]
    GenerateFirstBatch --> ExtractSpeaker["Extract speaker from first batch"]
    ExtractSpeaker --> GenerateRemainingBatches["Generate remaining batches"]
    GenerateRemainingBatches --> StreamOutput["Stream output in chunks"]
    StreamOutput --> |"params_infer_code.stream_speed"| YieldChunks["Yield audio chunks"]
```

Sources: [ChatTTS/core.py:453-501]() - The streaming logic is implemented in the `_infer` method when the `stream` parameter is set to `True`.

## Summary

The core architecture of ChatTTS is built around the central `Chat` class that orchestrates all components. The system follows a pipeline approach, starting with text normalization, optionally refining the text, generating audio codes using the GPT model, and finally decoding these codes into audio waveforms using the DVAE and Vocos components. 

The architecture is highly configurable through a hierarchical configuration system and supports multiple model sources, streaming capabilities, and voice customization through speaker embeddings.

---

