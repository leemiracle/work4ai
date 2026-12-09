# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/python-publish.yml](.github/workflows/python-publish.yml)
- [README.md](README.md)
- [audiolm_pytorch/__init__.py](audiolm_pytorch/__init__.py)
- [audiolm_pytorch/version.py](audiolm_pytorch/version.py)
- [setup.py](setup.py)

</details>



This document introduces the audiolm-pytorch repository, a PyTorch implementation of AudioLM - a language modeling approach to audio generation developed by Google Research. The repository provides a comprehensive framework for generating high-quality audio using hierarchical transformer models.

## Purpose and Scope

AudioLM applies language modeling principles to audio generation by treating audio as a sequence of discrete tokens that can be generated autoregressively. The audiolm-pytorch implementation enables:

- Unconditional audio generation
- Audio generation from audio prompts
- Text-to-audio generation (extending beyond the original AudioLM paper)
- Complete training infrastructure for all system components

This overview introduces the main components and architecture of the system. For details about specific components, refer to the [Architecture](#2) page and its subpages on the [Core AudioLM Model](#2.1), [Audio Codecs](#2.2), and [Feature Extractors](#2.3).

## System Architecture

The AudioLM system consists of multiple specialized components that work together in a hierarchical generation pipeline:

```mermaid
graph TD
    subgraph "Core Components"
        AudioLM["AudioLM Class"] --> |uses| SemT["SemanticTransformer"]
        AudioLM --> |uses| CoarseT["CoarseTransformer"]
        AudioLM --> |uses| FineT["FineTransformer"]
        AudioLM --> |uses| Codec["SoundStream/EncodecWrapper"]
        AudioLM --> |uses| FeatureExt["HubertWithKmeans/FairseqVQWav2Vec"]
    end
    
    subgraph "Training Infrastructure"
        STrain["SoundStreamTrainer"] --> |trains| Codec
        SemTrain["SemanticTransformerTrainer"] --> |trains| SemT
        CoarseTrain["CoarseTransformerTrainer"] --> |trains| CoarseT
        FineTrain["FineTransformerTrainer"] --> |trains| FineT
    end
    
    subgraph "Text Conditioning"
        T5Encoder["T5 Text Encoder"] --> |conditions| SemT
        T5Encoder --> |conditions| CoarseT
        T5Encoder --> |conditions| FineT
    end
```

Sources:
- [audiolm_pytorch/__init__.py:8-20]()
- [README.md:3-10]()
- [README.md:255-270]()

## Hierarchical Audio Generation Pipeline

AudioLM generates audio through three progressive levels of representation, organized in a hierarchical manner:

```mermaid
flowchart LR
    Audio["Raw Audio"] --> FeatureExtractor["HubertWithKmeans/VQWav2Vec"]
    Audio --> Codec["SoundStream/Encodec"]
    
    FeatureExtractor --> SemTokens["Semantic Tokens"]
    SemTokens --> SemTransformer["SemanticTransformer"]
    
    subgraph "Generation Process"
        direction TB
        Text["Optional Text"] --> TextEncoder["T5 Encoder"]
        TextEncoder --> |conditions| SemTransformer
        SemTransformer --> GenSemTokens["Generated Semantic Tokens"]
        GenSemTokens --> CoarseTransformer
        TextEncoder --> |conditions| CoarseTransformer
        CoarseTransformer --> CoarseTokens["Coarse Acoustic Tokens"]
        CoarseTokens --> FineTransformer
        TextEncoder --> |conditions| FineTransformer
        FineTransformer --> FineTokens["Fine Acoustic Tokens"]
    end
    
    FineTokens --> Decoder["Codec Decoder"]
    Decoder --> GeneratedAudio["Generated Audio"]
```

1. **Semantic Level**: The `SemanticTransformer` generates tokens that capture high-level content and meaning.
2. **Coarse Level**: The `CoarseTransformer` uses semantic tokens to generate coarse acoustic tokens that model the overall acoustic structure.
3. **Fine Level**: The `FineTransformer` uses coarse tokens to generate fine acoustic tokens that add acoustic details.

The final tokens are decoded back into audio using the codec's decoder.

Sources:
- [README.md:255-277]()
- [audiolm_pytorch/__init__.py:8-20]()

## Key Components

### AudioLM

The `AudioLM` class is the main orchestration component that integrates all other parts of the system into a unified interface for audio generation.

```mermaid
classDiagram
    class AudioLM {
        +wav2vec: Feature extractor
        +codec: Audio codec
        +semantic_transformer: Transformer
        +coarse_transformer: Transformer
        +fine_transformer: Transformer
        +audio_conditioner: Optional
        +forward()
        +device()
    }
    
    AudioLM --> SemanticTransformer
    AudioLM --> CoarseTransformer
    AudioLM --> FineTransformer
    AudioLM --> SoundStream
    AudioLM --> HubertWithKmeans
```

The `AudioLM` class can generate audio from scratch, from an audio prompt, or conditioned on text input.

Sources:
- [audiolm_pytorch/__init__.py:8]()
- [README.md:255-277]()

### Audio Codecs

The system supports two audio codecs for converting between raw audio and discrete tokens:

1. **SoundStream**: A neural audio codec with encoder, decoder, and vector quantization components. The repository includes a MIT-licensed implementation.

2. **EncodecWrapper**: A wrapper for Facebook's Encodec neural audio codec, providing the same interface as SoundStream.

Sources:
- [audiolm_pytorch/__init__.py:9-10]()
- [README.md:11]()
- [README.md:53-114]()

### Feature Extractors

Two feature extractors are supported:

1. **HubertWithKmeans**: Uses the HuBERT model with K-means clustering to extract semantic tokens from audio.
2. **FairseqVQWav2Vec**: Uses the VQ-Wav2Vec model to extract semantic tokens from audio.

Sources:
- [audiolm_pytorch/__init__.py:15-16]()
- [README.md:158-164]()

### Transformer Models

Three transformer models form the core of the audio generation process:

| Transformer | Purpose | Wrapper |
|-------------|---------|---------|
| `SemanticTransformer` | Generates semantic tokens | `SemanticTransformerWrapper` |
| `CoarseTransformer` | Generates coarse acoustic tokens | `CoarseTransformerWrapper` |
| `FineTransformer` | Generates fine acoustic tokens | `FineTransformerWrapper` |

Each transformer has a corresponding wrapper class that handles additional processing specific to its level.

Sources:
- [audiolm_pytorch/__init__.py:12-13]()
- [README.md:156-252]()

## Training Infrastructure

The repository provides dedicated trainer classes for each component:

```mermaid
graph TD
    subgraph "Training Pipeline"
        SoundStreamTrainer --> |trains| SoundStream
        SemanticTransformerTrainer --> |trains| SemanticTransformer
        CoarseTransformerTrainer --> |trains| CoarseTransformer
        FineTransformerTrainer --> |trains| FineTransformer
    end
    
    subgraph "Training Features"
        Accelerate["🤗 Accelerate"] --> |enables multi-GPU| Trainers["All Trainers"]
        WandB["Weights & Biases"] --> |tracks experiments| Trainers
        GradAccum["Gradient Accumulation"] --> |effective batch size| Trainers
        Checkpointing["Checkpoint Saving/Loading"] --> Trainers
    end
```

The training infrastructure supports multi-GPU training through Hugging Face's Accelerate library and experiment tracking with Weights & Biases.

Sources:
- [audiolm_pytorch/__init__.py:18]()
- [README.md:134-148]()
- [README.md:345-358]()

## Text Conditioning

The system extends AudioLM by supporting text conditioning, enabling text-to-audio generation capabilities. This uses a T5 text encoder to condition each transformer through either cross-attention or self-attention prefix conditioning.

This capability makes the system functionally similar to VALL-E (a text-to-speech model), which follows a comparable architecture.

Sources:
- [README.md:7-8]()
- [README.md:279-342]()

## Installation and Version

The current version is 2.4.0. The package can be installed via pip:

```bash
pip install audiolm-pytorch
```

Key dependencies include:
- PyTorch (>=2.1)
- Torchaudio
- Hugging Face Transformers and Accelerate
- Encodec
- Fairseq
- vector-quantize-pytorch

Sources:
- [audiolm_pytorch/version.py:1]()
- [setup.py:4-49]()
- [README.md:45-49]()

For detailed information about using the system for training and generation, refer to the [Installation and Usage](#4) page and its subpages on [Training Models](#4.1) and [Generating Audio](#4.2).

---

# Page: Architecture

# Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [audiolm_pytorch/audiolm_pytorch.py](audiolm_pytorch/audiolm_pytorch.py)
- [audiolm_pytorch/soundstream.py](audiolm_pytorch/soundstream.py)

</details>



This page provides a comprehensive overview of the AudioLM-PyTorch system architecture. It covers the core components, their relationships, and how they work together to implement AudioLM's hierarchical approach to audio generation. For information about training procedures, see [Training System](#3), and for installation and usage instructions, see [Installation and Usage](#4).

## High-Level Architecture Overview

AudioLM-PyTorch implements a hierarchical language modeling approach to audio generation, consisting of three main transformer models operating at different levels of audio abstraction, along with audio tokenization and feature extraction components.

```mermaid
graph TD
    subgraph "Core Components"
        AudioLM["AudioLM"] --> |uses| SemT["SemanticTransformer"]
        AudioLM --> |uses| CoarseT["CoarseTransformer"]
        AudioLM --> |uses| FineT["FineTransformer"]
        AudioLM --> |uses| Codec["SoundStream/EncodecWrapper"]
        AudioLM --> |uses| FeatureExt["HubertWithKmeans/FairseqVQWav2Vec"]
    end
    
    subgraph "Generation Process"
        Audio["Raw Audio"] -->|tokenized by| FeatureExt
        FeatureExt -->|semantic tokens| SemT
        SemT -->|semantic tokens| CoarseT
        Audio -->|encoded by| Codec
        Codec -->|acoustic tokens| CoarseT
        CoarseT -->|coarse tokens| FineT
        FineT -->|fine tokens| Codec
        Codec -->|decoded to| GeneratedAudio["Generated Audio"]
    end
    
    subgraph "Optional Conditioning"
        Text["Text Input"] -->|encoded by| T5["T5 Encoder"]
        T5 -->|conditions| SemT
        T5 -->|conditions| CoarseT
        T5 -->|conditions| FineT
    end
```

Sources: [audiolm_pytorch/audiolm_pytorch.py:562-1742]()

## Hierarchical Generation Approach

AudioLM employs a three-level hierarchical approach to audio generation, with each level modeling progressively finer details:

```mermaid
flowchart TB
    subgraph "Hierarchical Structure"
        direction TB
        A["Semantic Level<br>(High-level content)"] --> B["Coarse Level<br>(Acoustic structure)"]
        B --> C["Fine Level<br>(Acoustic details)"]
    end
    
    subgraph "Component Classes"
        direction TB
        D["SemanticTransformer<br>- Captures semantic content<br>- Input: semantic tokens<br>- Output: semantic tokens"] --> E["CoarseTransformer<br>- Models acoustic structure<br>- Input: semantic + coarse tokens<br>- Output: coarse tokens"]
        E --> F["FineTransformer<br>- Adds acoustic details<br>- Input: coarse + fine tokens<br>- Output: fine tokens"]
    end
```

Sources: [audiolm_pytorch/audiolm_pytorch.py:564-1366]()

## Core Components

### Transformer Base Class

All three transformer models in AudioLM share a common base transformer architecture with attention mechanisms and feed-forward networks.

```mermaid
classDiagram
    class Transformer {
        +dim: int
        +depth: int
        +heads: int
        +cross_attend: bool
        +flash_attn: bool
        +rel_pos_bias: RelativePositionBias
        +layers: ModuleList
        +norm: LayerNorm
        +forward()
    }
    
    class Attention {
        +dim: int
        +heads: int
        +causal: bool
        +flash: bool
        +to_q: Linear
        +to_kv: Linear
        +attend: Attend
        +to_out: Sequential
        +forward()
    }
    
    class FeedForward {
        +dim: int
        +inner_dim: int
        +GEGLU()
        +forward()
    }
    
    Transformer --> Attention: uses
    Transformer --> FeedForward: uses
    
    note for Transformer "Handles both self-attention and optional cross-attention"
    note for Attention "Supports flash attention, causal masking, and kv caching"
```

Sources: [audiolm_pytorch/audiolm_pytorch.py:410-560](), [audiolm_pytorch/audiolm_pytorch.py:264-406](), [audiolm_pytorch/audiolm_pytorch.py:251-260]()

### SemanticTransformer

The SemanticTransformer handles high-level semantic content modeling, working with tokens extracted from raw audio.

```mermaid
classDiagram
    class SemanticTransformer {
        +num_semantic_tokens: int
        +dim: int
        +depth: int
        +heads: int
        +has_condition: bool
        +semantic_embedding: Embedding
        +transformer: Transformer
        +to_logits: Linear
        +forward()
        +forward_with_cond_scale()
    }
    
    class SemanticTransformerWrapper {
        +transformer: SemanticTransformer
        +wav2vec: FeatureExtractor
        +unique_consecutive: bool
        +pad_id: int
        +eos_id: int
        +mask_prob: float
        +generate()
        +forward()
    }
    
    SemanticTransformerWrapper --> SemanticTransformer: wraps
```

Sources: [audiolm_pytorch/audiolm_pytorch.py:564-625](), [audiolm_pytorch/audiolm_pytorch.py:1372-1567]()

### CoarseTransformer

The CoarseTransformer generates coarse acoustic tokens based on semantic representations:

```mermaid
classDiagram
    class CoarseTransformer {
        +codebook_size: int
        +num_coarse_quantizers: int
        +dim: int
        +depth: int
        +num_semantic_tokens: int
        +has_condition: bool
        +semantic_embedding: Embedding
        +coarse_embedding: Embedding
        +transformer: Transformer
        +forward()
        +forward_with_cond_scale()
    }
    
    class CoarseTransformerWrapper {
        +transformer: CoarseTransformer
        +codec: AudioCodec
        +wav2vec: FeatureExtractor
        +num_coarse_quantizers: int
        +semantic_eos_id: int
        +coarse_eos_id: int
        +generate()
        +forward()
    }
    
    CoarseTransformerWrapper --> CoarseTransformer: wraps
```

Sources: [audiolm_pytorch/audiolm_pytorch.py:726-856](), [audiolm_pytorch/audiolm_pytorch.py:1569-1741]()

### FineTransformer

The FineTransformer adds fine-grained acoustic details based on the coarse tokens:

```mermaid
classDiagram
    class FineTransformer {
        +num_coarse_quantizers: int
        +num_fine_quantizers: int
        +codebook_size: int
        +dim: int
        +depth: int
        +has_condition: bool
        +coarse_embedding: Embedding
        +fine_embedding: Embedding
        +transformer: Transformer
        +forward()
        +forward_with_cond_scale()
    }
    
    note for FineTransformer "Uses specialized attention bias between corresponding time steps in coarse and fine sequences"
```

Sources: [audiolm_pytorch/audiolm_pytorch.py:992-1363]()

### Audio Codecs

AudioLM-PyTorch supports two audio codec options for tokenizing audio into discrete representations:

```mermaid
classDiagram
    class AudioCodec {
        <<interface>>
        +tokenize(audio)
        +decode_from_codebook_indices(indices)
    }
    
    class SoundStream {
        +encoder: Sequential
        +decoder: Sequential
        +rq: GroupedResidualVQ
        +codebook_size: int
        +rq_groups: int
        +target_sample_hz: int
        +tokenize()
        +decode_from_codebook_indices()
    }
    
    class EncodecWrapper {
        +model: Encodec
        +bandwidth: float
        +sample_rate: int
        +codebook_size: int
        +tokenize()
        +decode_from_codebook_indices()
    }
    
    AudioCodec <|-- SoundStream: implements
    AudioCodec <|-- EncodecWrapper: implements
```

Sources: [audiolm_pytorch/soundstream.py:451-996]()

## Generation Pipeline

The complete audio generation pipeline showing how components interact:

```mermaid
flowchart TB
    subgraph "Generation Process"
        direction TB
        PrimeWave["Prime Wave (Optional)"] --> FeatureExtractor["Feature Extractor"]
        TextInput["Text Input (Optional)"] --> T5["T5 Encoder"]
        
        FeatureExtractor --> SemTokens["Semantic Tokens"]
        SemTokens --> SemTransformer["SemanticTransformer"]
        T5 --> |conditions| SemTransformer
        
        SemTransformer --> GenSemTokens["Generated Semantic Tokens"]
        GenSemTokens --> CoarseTransformer["CoarseTransformer"]
        T5 --> |conditions| CoarseTransformer
        PrimeWave --> |optional acoustic prime| Codec["SoundStream/Encodec"]
        Codec --> |coarse tokens| CoarseTransformer
        
        CoarseTransformer --> GenCoarseTokens["Generated Coarse Tokens"]
        GenCoarseTokens --> FineTransformer["FineTransformer"]
        T5 --> |conditions| FineTransformer
        
        FineTransformer --> GenFineTokens["Generated Fine Tokens"]
        GenFineTokens --> Decoder["Codec Decoder"]
        
        Decoder --> GeneratedAudio["Generated Audio"]
    end
```

Sources: [audiolm_pytorch/audiolm_pytorch.py:1404-1510](), [audiolm_pytorch/audiolm_pytorch.py:1610-1740]()

## Sampling and Classifier-Free Guidance

AudioLM supports controlled generation with classifier-free guidance:

```mermaid
flowchart LR
    Input["Input Tokens"] --> CondModel["Model(cond_drop_prob=0)"]
    Input --> UncondModel["Model(cond_drop_prob=1)"]
    
    CondModel --> CondLogits["Conditional Logits"]
    UncondModel --> UncondLogits["Unconditional Logits"]
    
    CondLogits --> Scale["Scale Difference by cond_scale"]
    UncondLogits --> Add["Add"]
    Scale --> Add
    
    Add --> ScaledLogits["Scaled Logits"]
    ScaledLogits --> Sample["Sample Next Token"]
```

Sources: [audiolm_pytorch/audiolm_pytorch.py:640-668](), [audiolm_pytorch/audiolm_pytorch.py:818-855](), [audiolm_pytorch/audiolm_pytorch.py:1097-1134]()

## Key Implementation Details

### Attention Mechanisms

AudioLM implements several attention optimizations:

1. **Flash Attention** for efficient computation
2. **KV caching** for faster autoregressive generation
3. **Relative position bias** for better spatial awareness
4. **Value residual learning** for preventing attention concentration

Sources: [audiolm_pytorch/audiolm_pytorch.py:264-406]()

### Text Conditioning

Text conditioning uses T5 encoder with two implementation options:

1. **Cross-attention** (default): Text embeddings are processed through cross-attention layers
2. **Self-attention prefix**: Text embeddings are prepended to the sequence (VALL-E approach)

Sources: [audiolm_pytorch/audiolm_pytorch.py:595-606](), [audiolm_pytorch/audiolm_pytorch.py:607-619]()

### Architectural Optimization Features

The codebase includes several advanced features:

| Feature | Purpose | Implementation |
|---------|---------|----------------|
| Residual stream expansion | Multiple residual streams for information flow | HyperConnections library integration |
| Flash Attention | Memory-efficient attention | Optional in all transformers |
| Value residual learning | Preventing attention concentration | In Transformer implementation |
| KV caching | Efficient autoregressive sampling | In all transformer forward passes |
| Gradient shrinking | Helps with stability of attention networks | In Transformer implementation |

Sources: [audiolm_pytorch/audiolm_pytorch.py:446-447](), [audiolm_pytorch/audiolm_pytorch.py:478-479](), [audiolm_pytorch/audiolm_pytorch.py:390-406](), [audiolm_pytorch/audiolm_pytorch.py:477-478]()

## Component Communications

The data flow between components during generation:

```mermaid
sequenceDiagram
    participant Audio as Raw Audio
    participant FE as Feature Extractor
    participant Codec as Audio Codec
    participant ST as Semantic Transformer
    participant CT as Coarse Transformer
    participant FT as Fine Transformer
    
    Audio->>FE: Extract features
    FE->>ST: Semantic tokens
    ST->>ST: Generate semantic tokens
    ST->>CT: Semantic tokens
    
    Audio->>Codec: Encode
    Codec->>CT: Coarse tokens (for training)
    CT->>CT: Generate coarse tokens
    CT->>FT: Coarse tokens
    
    Codec->>FT: Fine tokens (for training)
    FT->>FT: Generate fine tokens
    FT->>Codec: Fine tokens
    Codec->>Audio: Decode to waveform
```

Sources: [audiolm_pytorch/audiolm_pytorch.py:1404-1510](), [audiolm_pytorch/audiolm_pytorch.py:1610-1740]()

This architecture overview provides a comprehensive understanding of how AudioLM-PyTorch implements the hierarchical audio generation approach, from the high-level structure to specific implementation details.

---

# Page: Core AudioLM Model

# Core AudioLM Model

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [audiolm_pytorch/audiolm_pytorch.py](audiolm_pytorch/audiolm_pytorch.py)

</details>



This document explains the core hierarchical architecture of AudioLM, a language modeling approach to audio generation. It focuses on the transformer-based components and their interactions during audio generation. For information on audio codecs used for tokenization, see [Audio Codecs](#2.2). For feature extractors that provide semantic representations, see [Feature Extractors](#2.3).

## Overview

AudioLM structures audio generation as a hierarchical language modeling problem using three specialized transformer models working together. This architecture models audio at multiple levels of abstraction:

1. **Semantic level**: Capturing high-level content and semantic meaning
2. **Coarse acoustic level**: Modeling overall acoustic structure
3. **Fine acoustic level**: Adding acoustic details for high fidelity

```mermaid
flowchart TD
    subgraph "AudioLM Core Architecture"
        direction TB
        
        AudioLM["AudioLM Class"]
        
        subgraph "Hierarchical Transformers"
            SemanticT["SemanticTransformer"]
            CoarseT["CoarseTransformer"]
            FineT["FineTransformer"]
        end
        
        AudioLM --> SemanticT
        AudioLM --> CoarseT
        AudioLM --> FineT
        
        SemanticT -->|"semantic tokens"| CoarseT
        CoarseT -->|"coarse tokens"| FineT
        
        Text[/"Optional Text Input"/] -.->|"conditions"| SemanticT
        Text -.->|"conditions"| CoarseT
        Text -.->|"conditions"| FineT
    end
```

Sources: [audiolm_pytorch/audiolm_pytorch.py:2141-2254]()

## The AudioLM Class

The `AudioLM` class serves as the primary interface to the model, orchestrating the three transformer components, feature extractors, and audio codec during both training and inference.

```mermaid
classDiagram
    class AudioLM {
        +wav2vec: Feature extractor
        +codec: Audio codec
        +semantic_transformer: SemanticTransformer
        +coarse_transformer: CoarseTransformer
        +fine_transformer: FineTransformer
        +audio_conditioner: Optional conditioner
        +forward()
        +device()
    }
    
    AudioLM --> SemanticTransformerWrapper
    AudioLM --> CoarseTransformerWrapper
    AudioLM --> FineTransformerWrapper
    
    class SemanticTransformerWrapper {
        +wav2vec: Feature extractor
        +transformer: SemanticTransformer
        +audio_conditioner: AudioConditionerBase
        +unique_consecutive: bool
        +generate()
        +forward()
    }
    
    class CoarseTransformerWrapper {
        +codec: Audio codec
        +wav2vec: Feature extractor
        +transformer: CoarseTransformer
        +audio_conditioner: AudioConditionerBase
        +generate()
        +forward()
    }
    
    class FineTransformerWrapper {
        +codec: Audio codec
        +transformer: FineTransformer
        +audio_conditioner: AudioConditionerBase
        +generate()
        +forward()
    }
```

Sources: [audiolm_pytorch/audiolm_pytorch.py:2141-2254](), [audiolm_pytorch/audiolm_pytorch.py:1372-1568](), [audiolm_pytorch/audiolm_pytorch.py:1569-1854](), [audiolm_pytorch/audiolm_pytorch.py:1856-2138]()

## Hierarchical Transformer Architecture

AudioLM uses three specialized transformer models with an autoregressive approach to generate the different token types. Each transformer builds upon the output of the previous one in the hierarchy.

### SemanticTransformer

The `SemanticTransformer` models high-level semantic content of audio:

```mermaid
flowchart TB
    subgraph "SemanticTransformer"
        direction TB
        SInput["Semantic Token Embeddings"] --> STrans["Transformer Layers"]
        TextEmb["Text Embeddings (optional)"] -.->|"conditions"| STrans
        STrans --> SLogits["Semantic Token Logits"]
        SLogits -->|"sample next token"| SOutput["Predicted Semantic Tokens"]
    end
    
    RawAudio["Raw Audio"] -->|"wav2vec\nextract features"| SInput
    SOutput -->|"input to"| CoarseTransformer
```

Sources: [audiolm_pytorch/audiolm_pytorch.py:564-725]()

Key features:
- Takes semantic tokens extracted from audio via feature extractor (HubertWithKmeans/VQWav2Vec)
- Optional text conditioning via T5 embeddings
- Autoregressive generation of semantic token sequence
- Supports classifier-free guidance for controlled generation
- Implements unique consecutive token processing to improve efficiency

### CoarseTransformer

The `CoarseTransformer` models coarse acoustic information based on semantic tokens:

```mermaid
flowchart TB
    subgraph "CoarseTransformer"
        direction TB
        CSInput["Semantic + Coarse Token Embeddings"] --> CTrans["Transformer Layers"]
        TextEmb["Text Embeddings (optional)"] -.->|"conditions"| CTrans
        CTrans --> CSLogits["Semantic Token Logits"]
        CTrans --> CCLogits["Coarse Token Logits"]
        CCLogits -->|"sample next token"| COutput["Predicted Coarse Tokens"]
    end
    
    SemanticTokens["Semantic Tokens"] --> CSInput
    CoarseTokens["Coarse Tokens (partial)"] --> CSInput
    COutput -->|"input to"| FineTransformer
```

Sources: [audiolm_pytorch/audiolm_pytorch.py:726-990]()

Key features:
- Takes semantic tokens from `SemanticTransformer` and coarse tokens from audio codec
- Outputs both semantic and coarse token predictions
- Uses quantizers organized in groups for coarse acoustic token modeling
- Implements cross-attention between semantic and coarse acoustic tokens
- Can be text-conditioned and supports classifier-free guidance

### FineTransformer

The `FineTransformer` adds fine acoustic details based on coarse acoustic tokens:

```mermaid
flowchart TB
    subgraph "FineTransformer"
        direction TB
        FCInput["Coarse + Fine Token Embeddings"] --> FTrans["Transformer Layers"]
        TextEmb["Text Embeddings (optional)"] -.->|"conditions"| FTrans
        FTrans --> FCLogits["Coarse Token Logits"]
        FTrans --> FFLogits["Fine Token Logits"]
        FFLogits -->|"sample next token"| FOutput["Predicted Fine Tokens"]
    end
    
    CoarseTokens["Coarse Tokens"] --> FCInput
    FineTokens["Fine Tokens (partial)"] --> FCInput
    FOutput -->|"combined with coarse tokens"| CodecDecoder["Codec Decoder"]
    CodecDecoder --> Audio["Generated Audio"]
```

Sources: [audiolm_pytorch/audiolm_pytorch.py:992-1368]()

Key features:
- Takes coarse tokens from `CoarseTransformer` and generates fine tokens
- Uses specialized attention mechanism between coarse and fine token positions
- Implements positional bias to enhance alignment between coarse and fine tokens
- Can be text-conditioned and supports classifier-free guidance
- Final tokens are decoded by the audio codec to produce the waveform

## Generation Process

The complete audio generation process in AudioLM follows this sequence:

```mermaid
sequenceDiagram
    participant User
    participant AudioLM
    participant SemanticTransformer
    participant CoarseTransformer
    participant FineTransformer
    participant Codec
    
    User->>AudioLM: request generation (optional text/prime audio)
    
    AudioLM->>SemanticTransformer: generate(text_embeds, prime_wave)
    
    loop Semantic Generation
        SemanticTransformer->>SemanticTransformer: sample next semantic token
    end
    
    SemanticTransformer-->>AudioLM: semantic_token_ids
    
    AudioLM->>CoarseTransformer: generate(semantic_token_ids, text_embeds)
    
    loop Coarse Generation
        CoarseTransformer->>CoarseTransformer: sample next coarse token per quantizer
    end
    
    CoarseTransformer-->>AudioLM: coarse_token_ids
    
    AudioLM->>FineTransformer: generate(coarse_token_ids, text_embeds)
    
    loop Fine Generation
        FineTransformer->>FineTransformer: sample next fine token per quantizer
    end
    
    FineTransformer-->>AudioLM: fine_token_ids
    
    AudioLM->>Codec: decode_from_codebook_indices(coarse_token_ids + fine_token_ids)
    Codec-->>AudioLM: generated_wave
    
    AudioLM-->>User: return generated audio
```

Sources: [audiolm_pytorch/audiolm_pytorch.py:2195-2254]()

## Core Transformer Implementation

All three specialized transformers build upon a common `Transformer` class that implements the core attention mechanism:

```mermaid
classDiagram
    class Transformer {
        +dim: Embedding dimension
        +depth: Number of layers
        +heads: Number of attention heads
        +rel_pos_bias: Relative position bias
        +add_value_residual: Value residual flag
        +cond_as_self_attn_prefix: Conditioning method
        +num_residual_streams: Number of residual streams
        +forward()
    }
    
    class SemanticTransformer {
        +dim: Embedding dimension
        +depth: Number of layers
        +heads: Number of attention heads
        +num_semantic_tokens: Codebook size
        +has_condition: Text conditioning flag
        +forward()
        +forward_with_cond_scale()
    }
    
    class CoarseTransformer {
        +dim: Embedding dimension 
        +depth: Number of layers
        +heads: Number of attention heads
        +num_semantic_tokens: Semantic codebook size
        +codebook_size: Acoustic codebook size
        +num_coarse_quantizers: Number of quantizers
        +has_condition: Text conditioning flag
        +forward()
        +forward_with_cond_scale()
    }
    
    class FineTransformer {
        +dim: Embedding dimension
        +depth: Number of layers 
        +heads: Number of attention heads
        +num_coarse_quantizers: Coarse quantizers
        +num_fine_quantizers: Fine quantizers
        +codebook_size: Acoustic codebook size
        +has_condition: Text conditioning flag
        +forward()
        +forward_with_cond_scale()
    }
    
    SemanticTransformer --> Transformer
    CoarseTransformer --> Transformer
    FineTransformer --> Transformer
```

Sources: [audiolm_pytorch/audiolm_pytorch.py:410-560]()

The base `Transformer` class includes key features such as:
- Multi-headed self-attention with relative positional bias
- Cross-attention for conditioning inputs
- Feed-forward networks with GEGLU activations
- Gradient shrinkage for training stability
- Value residual learning for improved attention
- Support for multiple residual streams
- KV-cache for efficient autoregressive generation
- Flash attention optimization option

## Text Conditioning

AudioLM supports text-conditioned audio generation through T5 text encodings:

```mermaid
flowchart LR
    subgraph "Text Conditioning"
        Text["Text Input"] --> T5["T5 Encoder"]
        T5 --> Embeddings["Text Embeddings"]
        
        Embeddings -->|"Cross-attention"| SemanticT["SemanticTransformer"]
        Embeddings -->|"Cross-attention"| CoarseT["CoarseTransformer"]
        Embeddings -->|"Cross-attention"| FineT["FineTransformer"]
        
        CFG["Classifier-Free Guidance"] -.->|"scale influence"| AllT["All Transformers"]
    end
```

Sources: [audiolm_pytorch/audiolm_pytorch.py:596-608](), [audiolm_pytorch/audiolm_pytorch.py:776-787](), [audiolm_pytorch/audiolm_pytorch.py:1039-1043]()

Text conditioning features:
- Uses T5 encoder to generate embeddings from text
- Can condition all three transformers independently
- Supports classifier-free guidance for controlled generation
- Offers two conditioning modes: cross-attention or self-attention prefix
- Can be dynamically disabled during training for robust generation

## Advanced Features

AudioLM implements several advanced features that improve generation quality:

### Classifier-Free Guidance

Each transformer implements a `forward_with_cond_scale` method that enables classifier-free guidance during generation:

```python
# Simplified implementation pattern
def forward_with_cond_scale(self, *args, cond_scale = 3, **kwargs):
    # Get conditional logits
    logits = self.forward(*args, cond_drop_prob = 0., **kwargs)
    
    # If no guidance needed, return conditional logits
    if cond_scale == 1 or not self.has_condition:
        return logits
    
    # Get unconditional logits
    null_logits = self.forward(*args, cond_drop_prob = 1., **kwargs)
    
    # Apply guidance scale
    scaled_logits = null_logits + (logits - null_logits) * cond_scale
    
    return scaled_logits
```

Sources: [audiolm_pytorch/audiolm_pytorch.py:640-668](), [audiolm_pytorch/audiolm_pytorch.py:818-855](), [audiolm_pytorch/audiolm_pytorch.py:1097-1133]()

### Key-Value Caching

For efficient autoregressive generation, all transformers implement KV caching to avoid redundant computation:

```mermaid
flowchart TD
    subgraph "KV Caching"
        direction TB
        Input["Input Tokens"] --> Process["Process New Tokens"]
        Process --> NewKV["Compute New KV Pairs"]
        CachedKV["Cached KV Pairs"] --> Concat["Concatenate with New KV"]
        Concat --> Output["Output Logits"]
        Concat --> UpdatedCache["Updated KV Cache"]
        UpdatedCache -->|"Next iteration"| CachedKV
    end
```

Sources: [audiolm_pytorch/audiolm_pytorch.py:461-494]()

### Value Residual Learning

AudioLM implements value residual learning to improve attention concentration in transformers:

```mermaid
flowchart LR
    subgraph "Value Residual Learning"
        V1["Initial Values"] --> Attn1["Attention Block 1"]
        Attn1 --> V1Res["Value Residual"]
        
        V1Res -->|"reuse as residual"| Attn2["Attention Block 2"]
        
        Attn2 --> V2Res["Updated Value Residual"]
    end
```

Sources: [audiolm_pytorch/audiolm_pytorch.py:354-359](), [audiolm_pytorch/audiolm_pytorch.py:532-535](), [audiolm_pytorch/audiolm_pytorch.py:459]()

## Usage Example

Here's how to use the AudioLM model for generation:

```python
# Initialize components (after training)
audiolm = AudioLM(
    wav2vec = wav2vec,             # Feature extractor
    codec = soundstream,           # Audio codec
    semantic_transformer = semantic_transformer,
    coarse_transformer = coarse_transformer,
    fine_transformer = fine_transformer
)

# Generate audio from text
generated_audio = audiolm(
    text = ["sound of birds chirping in a forest"],
    batch_size = 1
)

# Generate audio with a prime/prompt
generated_audio = audiolm(
    prime_wave = torch.tensor(...),  # Starting audio segment
    prime_wave_input_sample_hz = 16000,
    text = ["continuation of birds chirping"]
)
```

Sources: [audiolm_pytorch/audiolm_pytorch.py:2195-2254]()

## Conclusion

The Core AudioLM Model implements a powerful hierarchical approach to audio generation, treating it as a language modeling problem at multiple levels of abstraction. The three specialized transformers work together to progressively model audio from high-level semantic content to fine acoustic details, enabling high-quality audio generation with or without text conditioning.

---

# Page: Audio Codecs

# Audio Codecs

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [audiolm_pytorch/encodec.py](audiolm_pytorch/encodec.py)
- [audiolm_pytorch/soundstream.py](audiolm_pytorch/soundstream.py)

</details>



## Purpose and Scope

This document describes the audio codec systems in the audiolm-pytorch repository, which are responsible for converting between raw audio waveforms and discrete tokens. These codecs serve as the backbone of the hierarchical audio generation pipeline, providing the acoustic token representations that the coarse and fine transformers operate on. For information about the semantic representations extracted from audio, see [Feature Extractors](#2.3).

## Overview of Audio Codecs in AudioLM

Audio codecs in AudioLM serve a critical role in bridging the gap between continuous audio signals and discrete tokens that transformer models can process. They accomplish two key functions:
1. **Encoding**: Converting raw audio into a compressed latent representation and then quantizing it into discrete tokens
2. **Decoding**: Converting discrete tokens back into continuous audio signals

```mermaid
flowchart LR
    subgraph "AudioLM Pipeline"
        direction TB
        Raw["Raw Audio\nWaveform"] --> Codec["Audio Codec\n(SoundStream/EncodecWrapper)"]
        Codec --> |"Encode"| Tokens["Discrete Tokens\n(Coarse + Fine)"]
        Tokens --> CoarseT["CoarseTransformer"]
        Tokens --> FineT["FineTransformer"]
        CoarseT --> |"Generate"| GenCoarse["Generated\nCoarse Tokens"]
        GenCoarse --> FineT
        FineT --> |"Generate"| GenFine["Generated\nFine Tokens"]
        GenFine --> |"Decode"| Codec
        Codec --> |"Reconstruct"| Generated["Generated Audio\nWaveform"]
    end
```

The codebase provides two audio codec implementations:
1. **SoundStream**: A complete implementation that needs to be trained
2. **EncodecWrapper**: A wrapper around Meta AI's pre-trained Encodec model

Sources: [audiolm_pytorch/soundstream.py:451-1022](), [audiolm_pytorch/encodec.py:25-177]()

## SoundStream Architecture

SoundStream is a neural audio codec that compresses audio into discrete tokens while maintaining high perceptual quality through adversarial training.

```mermaid
classDiagram
    class SoundStream {
        +encoder: Sequential
        +decoder: Sequential
        +rq: GroupedResidualVQ/LFQ/FSQ
        +discriminators: ModuleList
        +stft_discriminator: ComplexSTFTDiscriminator
        +tokenize()
        +decode_from_codebook_indices()
        +decode()
        +forward()
    }
    
    class EncoderBlock {
        +ResidualUnit x3
        +CausalConv1d
    }
    
    class DecoderBlock {
        +CausalConvTranspose1d
        +ResidualUnit x3
    }
    
    class GroupedResidualVQ {
        +num_quantizers: int
        +codebook_size: int
        +get_output_from_indices()
    }
    
    class MultiScaleDiscriminator {
        +init_conv
        +conv_layers
        +final_conv
    }
    
    class ComplexSTFTDiscriminator {
        +init_conv
        +layers
        +final_conv
    }
    
    SoundStream *-- EncoderBlock: "Uses multiple"
    SoundStream *-- DecoderBlock: "Uses multiple"
    SoundStream *-- GroupedResidualVQ: "Vector quantization"
    SoundStream *-- MultiScaleDiscriminator: "Multiple scales"
    SoundStream *-- ComplexSTFTDiscriminator: "Frequency domain"
```

Sources: [audiolm_pytorch/soundstream.py:451-531](), [audiolm_pytorch/soundstream.py:691-710](), [audiolm_pytorch/soundstream.py:797-866]()

### Encoder-Decoder Architecture

The SoundStream encoder-decoder structure is designed to efficiently compress audio into latent representations while preserving acoustic quality.

```mermaid
flowchart TB
    subgraph "SoundStream Architecture"
        direction TB
        Audio["Raw Audio"] --> Encoder
        
        subgraph "Encoder"
            InitConv["CausalConv1d"] --> EncoderBlocks["EncoderBlocks\n(downsampling)"]
            EncoderBlocks --> FinalConv["CausalConv1d"]
        end
        
        Encoder --> Latent["Latent Representation"]
        
        Latent --> |"Optional"| EncoderAttn["LocalTransformer\n(attention)"]
        EncoderAttn --> Quantizer
        
        subgraph "Vector Quantizer"
            Quantizer["GroupedResidualVQ/LFQ/FSQ"] --> |"Discrete Tokens"| QuantizedLatent
        end
        
        QuantizedLatent --> |"Optional"| DecoderAttn["LocalTransformer\n(attention)"]
        DecoderAttn --> Decoder
        
        subgraph "Decoder"
            DecoderInitConv["CausalConv1d"] --> DecoderBlocks["DecoderBlocks\n(upsampling)"]
            DecoderBlocks --> DecoderFinalConv["CausalConv1d"]
        end
        
        Decoder --> ReconAudio["Reconstructed Audio"]
    end
```

The encoder consists of:
- An initial 1D causal convolution layer
- Multiple encoder blocks, each containing:
  - Three residual units with dilated causal convolutions
  - A downsampling causal convolution
- Optional local attention mechanism for capturing global dependencies
- Final 1D causal convolution to produce the latent representation

The decoder mirrors this structure in reverse:
- Initial 1D causal convolution
- Multiple decoder blocks, each containing:
  - A transposed causal convolution for upsampling
  - Three residual units with dilated causal convolutions
- Optional local attention mechanism
- Final 1D causal convolution to produce the audio waveform

Sources: [audiolm_pytorch/soundstream.py:371-380](), [audiolm_pytorch/soundstream.py:382-395](), [audiolm_pytorch/soundstream.py:527-531](), [audiolm_pytorch/soundstream.py:623-627]()

### Vector Quantization

SoundStream uses residual vector quantization to convert continuous latent representations into discrete tokens. The codebase provides three VQ implementations:

1. **GroupedResidualVQ**: Standard residual vector quantization with EMA codebook updates
2. **GroupedResidualLFQ**: Lookup-free quantizer for improved efficiency
3. **GroupedResidualFSQ**: Finite scalar quantizer for reduced memory usage

The vector quantization process:
1. Takes the continuous latent representation from the encoder
2. Sequentially quantizes the input through multiple codebooks, with each codebook capturing residual error
3. Produces codebook indices (tokens) and a quantized representation that can be decoded

Key parameters:
- `codebook_size`: Number of vectors in each codebook
- `num_quantizers`: Number of sequential codebooks (depth of residual quantization)
- `groups`: Number of groups for grouped quantization

Sources: [audiolm_pytorch/soundstream.py:554-609](), [audiolm_pytorch/soundstream.py:797-800]()

### Discriminators and Training

SoundStream employs multiple discriminators for adversarial training to ensure high perceptual quality:

1. **MultiScaleDiscriminator**: Operates on raw audio at multiple temporal scales
2. **ComplexSTFTDiscriminator**: Operates in the frequency domain using Short-Time Fourier Transform

The training process combines:
- Reconstruction loss: Ensuring accurate waveform reconstruction
- Multi-spectral reconstruction loss: Ensuring spectral similarity
- Adversarial loss: Improving perceptual quality through GAN training
- Feature matching loss: Matching intermediate discriminator features
- Commitment loss: Encouraging effective codebook usage

Sources: [audiolm_pytorch/soundstream.py:92-141](), [audiolm_pytorch/soundstream.py:173-310](), [audiolm_pytorch/soundstream.py:872-991]()

## EncodecWrapper

EncodecWrapper provides a convenient wrapper around Meta AI's pre-trained Encodec model, offering a drop-in replacement for SoundStream without requiring training.

```mermaid
flowchart LR
    subgraph "EncodecWrapper"
        direction TB
        Audio["Raw Audio"] --> Encodec["Meta AI EncodecModel"]
        Encodec --> |"encode()"| Codes["Encodec Codes"]
        Codes --> |"rearrange"| Tokens["Tokens\n(batch, timesteps, quantizers)"]
        
        Tokens --> |"decode_from_codebook_indices()"| DecodedAudio["Decoded Audio"]
    end
```

Key features:
- Uses Meta's pre-trained 24kHz Encodec model
- Adapts the Encodec interface to match SoundStream's API
- Supports the same tokenization and decoding functions
- Currently limited to 24kHz audio

Sources: [audiolm_pytorch/encodec.py:25-85](), [audiolm_pytorch/encodec.py:138-176]()

### Compatibility and Limitations

EncodecWrapper is designed to maintain API compatibility with SoundStream while leveraging Meta's pre-trained model:

| Feature | SoundStream | EncodecWrapper |
|---------|------------|----------------|
| Training required | Yes | No (uses pre-trained model) |
| Sample rate | Configurable | 24kHz only |
| Codebook size | Configurable | Fixed at 1024 |
| Number of quantizers | Configurable | Bandwidth-dependent |
| Customization | Full control | Limited to model parameters |
| Interface | Native | Adapted from Encodec |

The wrapper copies the codebook weights from Encodec to a ResidualVQ module to maintain compatibility with the broader AudioLM architecture.

Sources: [audiolm_pytorch/encodec.py:37-84](), [audiolm_pytorch/encodec.py:142-146]()

## Codec API and Usage

Both SoundStream and EncodecWrapper implement a common API for integration with the AudioLM pipeline:

### Core Methods

| Method | Description |
|--------|------------|
| `tokenize(audio)` | Converts raw audio to discrete tokens |
| `decode_from_codebook_indices(indices)` | Converts tokens back to audio |
| `forward(x, ...)` | Main processing function with various return options |
| `decode(x, ...)` | Decodes latent representations to audio |

### Usage Example Flow

```mermaid
sequenceDiagram
    participant Audio as "Raw Audio"
    participant Codec as "SoundStream/EncodecWrapper"
    participant Transformer as "Transformer Model"
    
    Audio->>Codec: forward(x, return_codes_only=True)
    Codec->>Transformer: Tokens (batch, timesteps, quantizers)
    Transformer->>Codec: Generated Tokens
    Codec->>Audio: decode_from_codebook_indices(tokens)
```

Key properties:
- `seq_len_multiple_of`: Required multiple for input sequence length
- `downsample_factor`: Total downsampling factor of the codec
- `codebook_size`: Size of each codebook
- `num_quantizers`: Number of sequential codebooks

Sources: [audiolm_pytorch/soundstream.py:691-710](), [audiolm_pytorch/soundstream.py:797-866](), [audiolm_pytorch/encodec.py:94-155]()

## Integration with AudioLM

The audio codecs integrate with the broader AudioLM architecture by providing discrete tokens for the coarse and fine transformers:

```mermaid
flowchart TB
    subgraph "AudioLM Audio Codec Integration"
        Raw["Raw Audio"] --> AudioFeatureExt["Audio Feature Extractor\n(HubertWithKmeans/VQWav2Vec)"]
        Raw --> AudioCodec["Audio Codec\n(SoundStream/EncodecWrapper)"]
        
        AudioFeatureExt --> |"Semantic Tokens"| SemTransformer["SemanticTransformer"]
        AudioCodec --> |"Coarse Tokens\n(first N quantizers)"| CoarseTransformer["CoarseTransformer"]
        AudioCodec --> |"Fine Tokens\n(remaining quantizers)"| FineTransformer["FineTransformer"]
        
        SemTransformer --> |"Generated\nSemantic Tokens"| CoarseTransformer
        CoarseTransformer --> |"Generated\nCoarse Tokens"| FineTransformer
        FineTransformer --> |"Generated\nFine Tokens"| AudioCodec
        AudioCodec --> |"decode_from_codebook_indices()"| GeneratedAudio["Generated Audio"]
    end
```

The codec tokens are divided into:
1. **Coarse acoustic tokens**: First few quantizers that capture general acoustic structure
2. **Fine acoustic tokens**: Remaining quantizers that add acoustic details and fidelity

During generation:
1. The semantic transformer generates semantic tokens
2. The coarse transformer generates coarse acoustic tokens conditioned on semantic tokens
3. The fine transformer generates fine acoustic tokens conditioned on coarse tokens
4. The audio codec decodes the combined tokens back into audio

Sources: [audiolm_pytorch/soundstream.py:691-699](), [audiolm_pytorch/encodec.py:138-155]()

## Default Configurations

The codebase provides default configurations for different use cases:

1. **AudioLMSoundStream**: Configured for speech generation at 16kHz
   - Strides: (2, 4, 5, 8)
   - Target sample rate: 16kHz
   - Number of quantizers: 12

2. **MusicLMSoundStream**: Configured for music generation at 24kHz
   - Strides: (3, 4, 5, 8)
   - Target sample rate: 24kHz
   - Number of quantizers: 12

Sources: [audiolm_pytorch/soundstream.py:999-1023]()

---

# Page: Feature Extractors

# Feature Extractors

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [audiolm_pytorch/hubert_kmeans.py](audiolm_pytorch/hubert_kmeans.py)
- [audiolm_pytorch/vq_wav2vec.py](audiolm_pytorch/vq_wav2vec.py)

</details>



Feature extractors in AudioLM-PyTorch are responsible for transforming raw audio waveforms into semantic tokens that capture high-level acoustic content. These components serve as the first step in the hierarchical audio generation process, extracting meaningful representations that the semantic transformer can then model. This page details the feature extraction components available in the codebase.

For information about the audio codec components that handle the coarse and fine acoustic tokens, see [Audio Codecs](#2.2).

## Overview of Feature Extractors

AudioLM-PyTorch implements two primary feature extractors:

1. **HubertWithKmeans** - Combines Facebook's HuBERT model with K-means clustering to extract and discretize semantic features
2. **FairseqVQWav2Vec** - Uses Facebook's VQ-Wav2Vec model, which has built-in vector quantization for feature extraction

Both extractors take raw audio as input and output discrete tokens that represent semantic information, but they differ in their architecture, implementation details, and optimal use cases.

```mermaid
flowchart LR
    Audio["Raw Audio Waveform"] --> FeatureExtractor
    
    subgraph FeatureExtractor["Feature Extractor"]
        direction TB
        subgraph Option1["HubertWithKmeans"]
            Hubert["Hubert Model"] --> KMeans["K-means Clustering"]
        end
        
        subgraph Option2["FairseqVQWav2Vec"]
            Wav2Vec["Wav2Vec Feature Extractor"] --> VQ["Vector Quantizer"]
        end
    end
    
    FeatureExtractor --> Tokens["Semantic Tokens"]
    Tokens --> SemanticTransformer["Semantic Transformer"]
```

Sources: [audiolm_pytorch/hubert_kmeans.py]()), [audiolm_pytorch/vq_wav2vec.py]())

## HubertWithKmeans

The `HubertWithKmeans` class combines Facebook's HuBERT (Hidden-Unit BERT) model with K-means clustering to extract and quantize semantic features from audio.

### Architecture and Implementation

```mermaid
flowchart TB
    Audio["Raw Audio"] --> Resample["Resample to 16kHz"]
    Resample --> Curtail["Curtail Length (Optional)"]
    Curtail --> HuBERT["HuBERT Neural Network\n(Layer 9 by default)"]
    HuBERT --> Features["Continuous Features"]
    Features --> KMeans["K-means Clustering"]
    KMeans --> Tokens["Semantic Tokens"]
    
    subgraph Config["Configuration"]
        CP["checkpoint_path"]
        KP["kmeans_path"]
        TSH["target_sample_hz=16000"]
        SLM["seq_len_multiple_of"]
        OL["output_layer=9"]
    end
    
    Config -.- HubertWithKmeans
```

Sources: [audiolm_pytorch/hubert_kmeans.py:37-121]())

`HubertWithKmeans` operates in two stages:
1. **Feature Extraction**: The HuBERT model processes audio waveforms to extract continuous representations
2. **Quantization**: K-means clustering transforms these continuous features into discrete tokens

The class accepts pre-trained checkpoints for both the HuBERT model and the K-means clustering model. It loads these models during initialization and provides methods to process audio through the complete pipeline.

### Key Properties

| Property | Description |
|----------|-------------|
| `groups` | Always returns 1 (single group of tokens) |
| `codebook_size` | Number of K-means clusters (vocabulary size) |
| `downsample_factor` | Factor by which the token sequence is shorter than the original audio (320) |

Sources: [audiolm_pytorch/hubert_kmeans.py:79-90]())

### Usage

The `forward` method processes audio and returns semantic tokens:

```python
tokens = hubert_kmeans_model(
    wav_input,               # [batch, time] audio waveforms
    flatten=True,            # whether to flatten the output tokens
    input_sample_hz=None     # sample rate of input (if different from target)
)
```

When `flatten=True` (default), it returns tokens as a single sequence. With `flatten=False`, tokens are returned in their original shape.

Sources: [audiolm_pytorch/hubert_kmeans.py:92-121]())

## FairseqVQWav2Vec

The `FairseqVQWav2Vec` class wraps Facebook's VQ-Wav2Vec model, which includes both feature extraction and vector quantization in a single model.

### Architecture and Implementation

```mermaid
flowchart TB
    Audio["Raw Audio"] --> Resample["Resample to 24kHz"]
    Resample --> Curtail["Curtail Length (Optional)"]
    Curtail --> FeatureExtractor["Wav2Vec Feature Extractor"]
    FeatureExtractor --> Features["Continuous Features"]
    Features --> VectorQuantizer["Vector Quantizer"]
    VectorQuantizer --> Tokens["Semantic Tokens"]
    
    subgraph Config["Configuration"]
        CP["checkpoint_path"]
        TSH["target_sample_hz=24000"]
        SLM["seq_len_multiple_of"]
    end
    
    Config -.- FairseqVQWav2Vec
```

Sources: [audiolm_pytorch/vq_wav2vec.py:19-81]())

Unlike `HubertWithKmeans`, which uses separate models for feature extraction and quantization, `FairseqVQWav2Vec` uses a model that integrates both steps. The VQ-Wav2Vec model first extracts features from audio and then uses its built-in vector quantizer to convert these features into discrete tokens.

### Key Properties

| Property | Description |
|----------|-------------|
| `groups` | Number of groups in the vector quantizer |
| `codebook_size` | Size of the codebook (vocabulary size) |
| `downsample_factor` | Factor by which the token sequence is shorter than the original audio (80) |

Sources: [audiolm_pytorch/vq_wav2vec.py:49-60]())

### Usage

The `forward` method is similar to that of `HubertWithKmeans`:

```python
tokens = vq_wav2vec_model(
    wav_input,               # [batch, time] audio waveforms
    flatten=True,            # whether to flatten the output tokens
    input_sample_hz=None     # sample rate of input (if different from target)
)
```

Sources: [audiolm_pytorch/vq_wav2vec.py:62-81]())

## Comparison of Feature Extractors

Both feature extractors serve the same purpose but have important differences:

| Feature | HubertWithKmeans | FairseqVQWav2Vec |
|---------|------------------|------------------|
| **Default target sample rate** | 16000 Hz | 24000 Hz |
| **Downsample factor** | 320 | 80 |
| **Components** | Separate HuBERT + K-means | Integrated VQ-Wav2Vec |
| **Required checkpoints** | Two (HuBERT model + K-means) | One (VQ-Wav2Vec) |
| **Implementation origin** | fairseq + joblib | fairseq |

Sources: [audiolm_pytorch/hubert_kmeans.py:37-121]()), [audiolm_pytorch/vq_wav2vec.py:19-81]())

## Integration with AudioLM

The feature extractors integrate into the AudioLM pipeline as the first stage of processing, extracting semantic tokens that form the foundation of the hierarchical generation process.

```mermaid
flowchart LR
    subgraph "Audio Processing Pipeline"
        direction LR
        Audio["Raw Audio"] --> FeatureExtractor["Feature Extractor\n(HubertWithKmeans or FairseqVQWav2Vec)"]
        FeatureExtractor --> SemanticTokens["Semantic Tokens"]
        
        Audio --> Codec["Audio Codec\n(SoundStream or EncodecWrapper)"]
        Codec --> CodecTokens["Codec Tokens"]
        
        SemanticTokens --> SemTransformer["Semantic Transformer"]
        SemTransformer --> GenSemanticTokens["Generated Semantic Tokens"]
        
        GenSemanticTokens --> CoarseTransformer["Coarse Transformer"]
        CodecTokens --> CoarseTransformer
        
        CoarseTransformer --> FineTransformer["Fine Transformer"]
        CodecTokens --> FineTransformer
        
        FineTransformer --> CodecDecoder["Codec Decoder"]
        CodecDecoder --> GeneratedAudio["Generated Audio"]
    end
```

Sources: [audiolm_pytorch/hubert_kmeans.py]()), [audiolm_pytorch/vq_wav2vec.py]())

The feature extractors create a bottleneck that captures high-level semantic information while discarding fine acoustic details. This semantic representation allows the model to focus on content and structure rather than exact acoustic reproduction, which is handled by the coarse and fine transformers.

## Common Implementation Patterns

Both feature extractors share several implementation patterns:

1. **Pre-trained model loading**: Both load pre-trained models from fairseq
2. **Audio preprocessing**: Both support resampling and optional sequence length adjustment
3. **Inference mode**: Both use `torch.inference_mode()` for their forward methods
4. **Flatten option**: Both provide an option to flatten the output tokens or maintain their original shape

Sources: [audiolm_pytorch/hubert_kmeans.py:92-121]()), [audiolm_pytorch/vq_wav2vec.py:62-81]())

## Usage Considerations

When deciding which feature extractor to use:

- `HubertWithKmeans` typically produces higher-quality semantic representations but requires two separate models
- `FairseqVQWav2Vec` has a lower downsample factor (80 vs. 320), resulting in longer token sequences which may capture more temporal detail
- Different pre-trained checkpoints may be optimized for different types of audio content

The choice of feature extractor impacts the quality and characteristics of the generated audio, as it determines the semantic information that forms the basis of the generation process.

---

# Page: Training System

# Training System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [audiolm_pytorch/trainer.py](audiolm_pytorch/trainer.py)

</details>



The AudioLM-PyTorch training system provides the infrastructure for training all components of the AudioLM architecture. This page documents the training classes, their common patterns, and how they work together to train the complete hierarchical audio generation system. For information about the architecture of the core models being trained, see [Architecture](#2).

## Overview

The training system consists of four specialized trainer classes, each responsible for training a specific component of the AudioLM system:

```mermaid
flowchart TB
    subgraph "Trainer Classes"
        SoundStreamTrainer["SoundStreamTrainer"] --> |trains| SoundStream["SoundStream/EncodecWrapper"]
        SemanticTransformerTrainer["SemanticTransformerTrainer"] --> |trains| SemanticTransformer["SemanticTransformer"]
        CoarseTransformerTrainer["CoarseTransformerTrainer"] --> |trains| CoarseTransformer["CoarseTransformer"]
        FineTransformerTrainer["FineTransformerTrainer"] --> |trains| FineTransformer["FineTransformer"]
    end
    
    subgraph "Training Infrastructure"
        Accelerator["🤗 Accelerator"] --- SoundStreamTrainer
        Accelerator --- SemanticTransformerTrainer
        Accelerator --- CoarseTransformerTrainer
        Accelerator --- FineTransformerTrainer
        
        WandB["Weights & Biases"] -.- SoundStreamTrainer
        WandB -.- SemanticTransformerTrainer
        WandB -.- CoarseTransformerTrainer
        WandB -.- FineTransformerTrainer
        
        DatasetHandling["Dataset Handling"] --- SoundStreamTrainer
        DatasetHandling --- SemanticTransformerTrainer
        DatasetHandling --- CoarseTransformerTrainer
        DatasetHandling --- FineTransformerTrainer
    end
```

Sources: [audiolm_pytorch/trainer.py:212-714](), [audiolm_pytorch/trainer.py:717-1006](), [audiolm_pytorch/trainer.py:1010-1308](), [audiolm_pytorch/trainer.py:1312-1605]()

## Common Trainer Architecture

All trainer classes in AudioLM-PyTorch share a common architectural pattern, promoting code reuse and consistency. Each trainer follows this general structure:

```mermaid
classDiagram
    class BaseTrainer {
        +model: Module
        +register_buffer('steps', tensor(0))
        +num_train_steps: int
        +batch_size: int
        +grad_accum_every: int
        +optim: Optimizer
        +max_grad_norm: float
        +dl: DataLoader
        +valid_dl: DataLoader
        +save_model_every: int
        +save_results_every: int
        +results_folder: Path
        +train_step()
        +train()
        +save(path)
        +load(path)
        +print(msg)
        +device: torch.device
        +is_main: bool
    }
    
    class SoundStreamTrainer {
        +soundstream: SoundStream
        +ema_soundstream: EMA
        +multiscale_discriminator_iter()
        +set_model_as_ema_model_()
    }
    
    class SemanticTransformerTrainer {
        +wav2vec: FairseqVQWav2Vec|HubertWithKmeans
        +transformer: SemanticTransformer
        +train_wrapper: SemanticTransformerWrapper
        +generate(*args, **kwargs)
    }
    
    class CoarseTransformerTrainer {
        +transformer: CoarseTransformer
        +codec: SoundStream|EncodecWrapper
        +wav2vec: FairseqVQWav2Vec|HubertWithKmeans
        +train_wrapper: CoarseTransformerWrapper
        +generate(*args, **kwargs)
    }
    
    class FineTransformerTrainer {
        +transformer: FineTransformer
        +codec: SoundStream|EncodecWrapper
        +train_wrapper: FineTransformerWrapper
        +generate(*args, **kwargs)
    }
    
    BaseTrainer <|-- SoundStreamTrainer
    BaseTrainer <|-- SemanticTransformerTrainer
    BaseTrainer <|-- CoarseTransformerTrainer
    BaseTrainer <|-- FineTransformerTrainer
```

Sources: [audiolm_pytorch/trainer.py:212-714](), [audiolm_pytorch/trainer.py:717-1006](), [audiolm_pytorch/trainer.py:1010-1308](), [audiolm_pytorch/trainer.py:1312-1605]()

### Key Shared Components

All trainers incorporate:

1. **Accelerator Integration**: Seamless multi-GPU training through Hugging Face's Accelerator
2. **Optimizer Management**: Handling optimizer state, gradient accumulation, and learning rate scheduling
3. **Checkpointing**: Periodic model saving and loading with version tracking
4. **Validation**: Evaluation on a validation dataset during training
5. **Logging**: Support for console output and optional Weights & Biases integration
6. **Progress Tracking**: Tracking training steps and early stopping

## Trainer Classes

### SoundStreamTrainer

The `SoundStreamTrainer` is responsible for training the neural audio codec (SoundStream or EncodecWrapper), which compresses raw audio into discrete tokens and reconstructs audio from these tokens.

```mermaid
flowchart LR
    subgraph "SoundStreamTrainer"
        direction TB
        Init["Initialize"]
        TrainLoop["Training Loop"]
        Disc["Update Discriminators"]
        Gen["Update Generator"]
        Save["Save Checkpoints"]
        
        Init --> TrainLoop
        TrainLoop --> Gen
        TrainLoop --> Disc
        TrainLoop --> Save
    end
    
    AudioFiles["Audio Files"] --> SoundStreamTrainer
    SoundStreamTrainer --> TrainedCodec["Trained SoundStream/Encodec"]
    
    subgraph "Loss Components"
        ReconLoss["Reconstruction Loss"]
        AdversarialLoss["Adversarial Loss"]
        FeatureLoss["Feature Matching Loss"]
        SpectralLoss["Multi-Spectral Recon Loss"]
        CommitmentLoss["Commitment Loss"]
    end
    
    Gen -.-> ReconLoss & AdversarialLoss & FeatureLoss & SpectralLoss & CommitmentLoss
```

Sources: [audiolm_pytorch/trainer.py:212-714]()

Key features:

- **Dual Optimization**: Manages both generator (encoder/decoder) and discriminator optimizers
- **EMA Support**: Maintains an exponential moving average of model weights
- **Multiple Discriminators**: Handles multiple scale discriminators and STFT discriminator
- **Gradient Penalty**: Applies gradient penalty for improved GAN training stability

### SemanticTransformerTrainer

The `SemanticTransformerTrainer` trains the semantic transformer, which models high-level semantic content from audio extracted by wav2vec or HuBERT.

```mermaid
flowchart LR
    subgraph "SemanticTransformerTrainer"
        direction TB
        Init["Initialize"]
        DataPrep["Data Preparation"]
        TrainLoop["Training Loop"]
        Validate["Validation"]
        Save["Save Checkpoints"]
        
        Init --> DataPrep
        DataPrep --> TrainLoop
        TrainLoop --> Validate
        TrainLoop --> Save
    end
    
    AudioFiles["Audio Files"] --> |extract features| SemanticTransformerTrainer
    SemanticTransformerTrainer --> TrainedModel["Trained SemanticTransformer"]
    
    FeatExtractor["HubertWithKmeans/
    FairseqVQWav2Vec"] --> |used by| SemanticTransformerTrainer
    TextCond["Text Conditioning"] -.-> |optional| SemanticTransformerTrainer
```

Sources: [audiolm_pytorch/trainer.py:717-1006]()

Key features:

- **Feature Extraction**: Integrates with wav2vec or HuBERT for extracting semantic tokens
- **Text Conditioning**: Supports optional text conditioning for text-to-audio generation
- **Dataset Flexibility**: Can work with custom datasets for specialized training

### CoarseTransformerTrainer

The `CoarseTransformerTrainer` trains the coarse transformer, which predicts coarse acoustic tokens based on semantic tokens.

```mermaid
flowchart LR
    subgraph "CoarseTransformerTrainer"
        direction TB
        Init["Initialize"]
        DataPrep["Data Preparation"]
        TrainLoop["Training Loop"]
        GetSemantic["Get Semantic Tokens"]
        PredictCoarse["Predict Coarse Tokens"]
        Validate["Validation"]
        Save["Save Checkpoints"]
        
        Init --> DataPrep
        DataPrep --> TrainLoop
        TrainLoop --> GetSemantic
        GetSemantic --> PredictCoarse
        TrainLoop --> Validate
        TrainLoop --> Save
    end
    
    AudioFiles["Audio Files"] --> CoarseTransformerTrainer
    CoarseTransformerTrainer --> TrainedModel["Trained CoarseTransformer"]
    
    SoundStream["SoundStream/EncodecWrapper"] --> |tokenize audio| CoarseTransformerTrainer
    FeatExtractor["HubertWithKmeans/
    FairseqVQWav2Vec"] --> |extract semantic tokens| CoarseTransformerTrainer
    TextCond["Text Conditioning"] -.-> |optional| CoarseTransformerTrainer
```

Sources: [audiolm_pytorch/trainer.py:1010-1308]()

Key features:

- **Dual Resampling**: Handles different sample rates for semantic and acoustic tokens
- **Transformer Wrapper**: Uses `CoarseTransformerWrapper` to handle the training workflow
- **Codec Integration**: Works with the trained audio codec for acoustic tokenization

### FineTransformerTrainer

The `FineTransformerTrainer` trains the fine transformer, which predicts fine acoustic tokens based on coarse acoustic tokens.

```mermaid
flowchart LR
    subgraph "FineTransformerTrainer"
        direction TB
        Init["Initialize"]
        DataPrep["Data Preparation"]
        TrainLoop["Training Loop"]
        GetCoarse["Get Coarse Tokens"]
        PredictFine["Predict Fine Tokens"]
        Validate["Validation"]
        Save["Save Checkpoints"]
        
        Init --> DataPrep
        DataPrep --> TrainLoop
        TrainLoop --> GetCoarse
        GetCoarse --> PredictFine
        TrainLoop --> Validate
        TrainLoop --> Save
    end
    
    AudioFiles["Audio Files"] --> FineTransformerTrainer
    FineTransformerTrainer --> TrainedModel["Trained FineTransformer"]
    
    SoundStream["SoundStream/EncodecWrapper"] --> |tokenize audio| FineTransformerTrainer
    TextCond["Text Conditioning"] -.-> |optional| FineTransformerTrainer
```

Sources: [audiolm_pytorch/trainer.py:1312-1605]()

Key features:

- **Fine Detail Modeling**: Specialized for modeling the fine-grained acoustic details
- **Token Structure**: Handles the relationship between coarse and fine acoustic tokens
- **Transformer Wrapper**: Uses `FineTransformerWrapper` to handle the training workflow

## Training Process

The training process follows a common pattern across all trainers:

```mermaid
flowchart TD
    subgraph "Training Loop"
        direction LR
        Init["Initialize 
        Trainer & Model"] --> LoadData["Load Data Batch"]
        LoadData --> Forward["Forward Pass"]
        Forward --> CalcLoss["Calculate Loss"]
        CalcLoss --> Backward["Backward Pass"]
        Backward --> GradNorm["Clip Gradient Norm"]
        GradNorm --> OptimStep["Optimizer Step"]
        OptimStep --> Logging["Log Progress"]
        Logging --> Validate["Validate (periodically)"]
        Validate --> Save["Save Checkpoint 
        (periodically)"]
        Save --> |next batch| LoadData
    end
    
    FinishCheck["Check if
    num_train_steps
    reached"] -- "No" --> LoadData
    Save --> FinishCheck
    FinishCheck -- "Yes" --> End["End Training"]
```

Sources: [audiolm_pytorch/trainer.py:555-705](), [audiolm_pytorch/trainer.py:927-998](), [audiolm_pytorch/trainer.py:1222-1307](), [audiolm_pytorch/trainer.py:1526-1603]()

### Data Handling

Data handling involves several key steps:

1. **Dataset Creation**: Audio files are loaded from a folder or a custom dataset is provided
2. **Train/Validation Split**: Data is split into training and validation sets
3. **Batch Preparation**: Data is batched and processed appropriately for each model
4. **Dataloader Cycling**: Infinite data iteration with `cycle()` function

```python
# Dataset creation example for SemanticTransformerTrainer
self.ds = SoundDataset(
    folder,
    max_length = data_max_length,
    target_sample_hz = wav2vec.target_sample_hz,
    seq_len_multiple_of = wav2vec.seq_len_multiple_of
)

# Train/val split
train_size = int((1 - valid_frac) * len(self.ds))
valid_size = len(self.ds) - train_size
self.ds, self.valid_ds = random_split(self.ds, [train_size, valid_size], 
                                      generator = torch.Generator().manual_seed(random_split_seed))

# DataLoader creation
self.dl = get_dataloader(self.ds, batch_size = batch_size, shuffle = True, drop_last = drop_last)
self.valid_dl = get_dataloader(self.valid_ds, batch_size = batch_size, shuffle = True, drop_last = drop_last)

# Cycling
self.dl_iter = cycle(self.dl)
self.valid_dl_iter = cycle(self.valid_dl)
```

Sources: [audiolm_pytorch/trainer.py:795-843]()

### Gradient Accumulation

To effectively increase batch size without increasing memory requirements, all trainers implement gradient accumulation:

```mermaid
flowchart LR
    subgraph "Gradient Accumulation (grad_accum_every=4)"
        direction TB
        Batch1["Process Batch 1"] --> Loss1["Loss/grad_accum_every"]
        Loss1 --> Backward1["backward()"]
        Batch2["Process Batch 2"] --> Loss2["Loss/grad_accum_every"]
        Loss2 --> Backward2["backward()"]
        Batch3["Process Batch 3"] --> Loss3["Loss/grad_accum_every"]
        Loss3 --> Backward3["backward()"]
        Batch4["Process Batch 4"] --> Loss4["Loss/grad_accum_every"]
        Loss4 --> Backward4["backward()"]
        
        Backward1 & Backward2 & Backward3 & Backward4 --> GradClip["Clip Gradients"]
        GradClip --> OptStep["optimizer.step()"]
        OptStep --> ZeroGrad["optimizer.zero_grad()"]
    end
```

Sources: [audiolm_pytorch/trainer.py:940-952](), [audiolm_pytorch/trainer.py:1235-1248](), [audiolm_pytorch/trainer.py:1539-1551]()

### Checkpointing System

The training system implements a robust checkpointing mechanism:

1. **Regular Saving**: Models are saved at intervals defined by `save_model_every`
2. **Version Tracking**: Saved checkpoints include version information
3. **Optimizer State**: Optimizer state is saved for resuming training
4. **Step Counting**: Training step is embedded in the filename for easy tracking
5. **Load Capability**: Models can be loaded from checkpoints with automatic step resumption

```python
# Save method example from SemanticTransformerTrainer
def save(self, path):
    pkg = dict(
        model = self.accelerator.get_state_dict(self.transformer),
        optim = self.optim.state_dict(),
        version = __version__
    )
    torch.save(pkg, path)

# Load method example from SemanticTransformerTrainer
def load(self, path):
    transformer = self.accelerator.unwrap_model(self.transformer)
    pkg = transformer.load(path)
    # trainer-specific things
    self.optim.load_state_dict(pkg['optim'])
    
    # + 1 to start from the next step and avoid overwriting the last checkpoint
    self.steps = torch.tensor([checkpoint_num_steps(path) + 1], device=self.device)
```

Sources: [audiolm_pytorch/trainer.py:862-877](), [audiolm_pytorch/trainer.py:1165-1180](), [audiolm_pytorch/trainer.py:1462-1477]()

## Multi-GPU Training

AudioLM-PyTorch supports distributed training across multiple GPUs through Hugging Face's Accelerator:

```mermaid
flowchart TB
    subgraph "Multi-GPU Training Setup"
        direction LR
        Init["Initialize Accelerator"] --> PrepModels["Prepare Models"]
        PrepModels --> PrepOptim["Prepare Optimizers"]
        PrepOptim --> PrepData["Prepare DataLoaders"]
        
        subgraph "During Training"
            Sync["Synchronization Points"] --> NoSync["No Sync Context"]
            NoSync --> GradAccum["Gradient Accumulation"]
            GradAccum --> WaitForAll["Wait For Everyone"]
        end
        
        PrepData --> Sync
    end
    
    Command["accelerate launch train.py"] --> Init
```

Sources: [audiolm_pytorch/trainer.py:267-280](), [audiolm_pytorch/trainer.py:753-760]()

Key elements of the multi-GPU training system:

1. **Accelerator Configuration**: Users can configure via `accelerate config` command
2. **Model Preparation**: Models, optimizers, and dataloaders are prepared with the accelerator
3. **Gradient Synchronization**: `no_sync` context manages when gradients are synchronized
4. **Process Coordination**: `wait_for_everyone()` ensures all processes are synchronized at key points
5. **Main Process Actions**: `is_main` property determines which process performs actions like saving

To use multi-GPU training, the repo provides simple instructions:

```bash
# At project root
accelerate config

# Then in the same directory
accelerate launch train.py
```

Sources: [README.md:350-358]()

## Experiment Tracking with Weights & Biases

All trainers integrate with Weights & Biases for experiment tracking:

```mermaid
flowchart LR
    subgraph "Weights & Biases Integration"
        direction TB
        SetFlag["use_wandb_tracking = True"] --> InitTracker["Initialize Tracker"]
        InitTracker --> Context["Use wandb_tracker Context"]
        Context --> LogMetrics["Log Metrics"]
        LogMetrics --> SaveModel["Save Models to WandB"]
        SaveModel --> EndTracker["End Tracking"]
    end
    
    Trainer["Trainer Class"] --> SetFlag
    SetFlag --> TrainingLoop["Training Loop with Tracking"]
```

Sources: [audiolm_pytorch/trainer.py:268-275](), [audiolm_pytorch/trainer.py:522-537](), [audiolm_pytorch/trainer.py:910-925]()

Enabling WandB tracking is straightforward:

```python
# Enable WandB tracking
trainer = SoundStreamTrainer(
    soundstream,
    ...,
    use_wandb_tracking = True
)

# Use contextmanager for tracking
with trainer.wandb_tracker(project = 'soundstream', run = 'baseline'):
    trainer.train()
```

Sources: [README.md:138-148]()

## Conclusion

The AudioLM-PyTorch training system provides a comprehensive infrastructure for training all components of the AudioLM architecture. Through the four specialized trainer classes, it manages the complex training process for each component while sharing common patterns and infrastructure. The system supports both single-GPU and multi-GPU training configurations, with robust checkpointing and optional experiment tracking through Weights & Biases.

By following the hierarchical training approach - first training the codec, then the semantic, coarse, and fine transformers - users can train the complete AudioLM system for high-quality audio generation with or without text conditioning.

---

# Page: Training Pipeline

# Training Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [audiolm_pytorch/optimizer.py](audiolm_pytorch/optimizer.py)
- [audiolm_pytorch/trainer.py](audiolm_pytorch/trainer.py)

</details>



This page details the training infrastructure and process for all components of the AudioLM system. The training pipeline consists of four distinct trainers that handle the different components of the audio generation model: `SoundStreamTrainer` for the neural audio codec, and three transformer trainers (`SemanticTransformerTrainer`, `CoarseTransformerTrainer`, and `FineTransformerTrainer`) for the hierarchical generation model. For information about the architecture of these components, see [Core AudioLM Model](#2.1) and [Audio Codecs](#2.2).

## Training Overview

The AudioLM training pipeline follows a staged approach where each component is trained separately. Training proceeds in the following order:

1. Train the `SoundStream` codec using `SoundStreamTrainer` to compress audio into discrete tokens
2. Train the `SemanticTransformer` using `SemanticTransformerTrainer` to model semantic tokens
3. Train the `CoarseTransformer` using `CoarseTransformerTrainer` to generate coarse acoustic tokens 
4. Train the `FineTransformer` using `FineTransformerTrainer` to generate fine acoustic tokens

```mermaid
flowchart TD
    subgraph "Training Pipeline"
        direction TB
        
        Audio["Audio Dataset"] --> SDatasets["SoundDataset"]
        
        SDatasets --> |"Raw Audio"| SSTrainer["SoundStreamTrainer"]
        SSTrainer --> |"Trains"| SoundStream

        SDatasets --> |"Raw Audio"| SemTrainer["SemanticTransformerTrainer"]
        SemTrainer --> |"Trains"| SemTransformer["SemanticTransformer"]
        
        SDatasets --> |"Raw Audio"| CoarseTrainer["CoarseTransformerTrainer"]
        CoarseTrainer --> |"Trains"| CoarseTransformer
        
        SDatasets --> |"Raw Audio"| FineTrainer["FineTransformerTrainer"]
        FineTrainer --> |"Trains"| FineTransformer
        
        Wav2Vec["Feature Extractor\n(HubertWithKmeans/FairseqVQWav2Vec)"] --> SemTrainer
        Wav2Vec --> CoarseTrainer
        
        SoundStream --> CoarseTrainer
        SoundStream --> FineTrainer
    end
    
    subgraph "Training Infrastructure"
        OptimizerWithWarmup["OptimizerWithWarmupSchedule"]
        HFAccelerator["🤗 Accelerator"]
        WandBTracking["Weights & Biases\nTracking"]
        Checkpointing["Model Checkpointing"]
    end
    
    OptimizerWithWarmup -.-> SSTrainer
    OptimizerWithWarmup -.-> SemTrainer
    OptimizerWithWarmup -.-> CoarseTrainer
    OptimizerWithWarmup -.-> FineTrainer
    
    HFAccelerator -.-> SSTrainer
    HFAccelerator -.-> SemTrainer
    HFAccelerator -.-> CoarseTrainer
    HFAccelerator -.-> FineTrainer
    
    WandBTracking -.-> SSTrainer
    WandBTracking -.-> SemTrainer
    WandBTracking -.-> CoarseTrainer
    WandBTracking -.-> FineTrainer
    
    Checkpointing -.-> SSTrainer
    Checkpointing -.-> SemTrainer
    Checkpointing -.-> CoarseTrainer
    Checkpointing -.-> FineTrainer
```

Sources: [audiolm_pytorch/trainer.py:212-713](), [audiolm_pytorch/trainer.py:717-1008](), [audiolm_pytorch/trainer.py:1012-1308](), [audiolm_pytorch/trainer.py:1312-1605]()

## Common Training Infrastructure

All trainers share common infrastructure components that facilitate the training process:

```mermaid
classDiagram
    class "Accelerator" {
        - distributed_type
        - is_main_process
        - prepare()
        - wait_for_everyone()
        - backward()
        - clip_grad_norm_()
    }
    
    class "OptimizerWithWarmupSchedule" {
        - optimizer
        - scheduler
        - warmup
        - state_dict()
        - load_state_dict()
        - zero_grad()
        - step()
    }
    
    class "BaseTrainer" {
        - accelerator
        - num_train_steps
        - batch_size
        - grad_accum_every
        - max_grad_norm
        - save_model_every
        - save_results_every
        - results_folder
        + train()
        + train_step()
        + save()
        + load()
    }
    
    BaseTrainer --> Accelerator : uses
    BaseTrainer --> OptimizerWithWarmupSchedule : uses
```

Sources: [audiolm_pytorch/trainer.py:165-209](), [audiolm_pytorch/trainer.py:56-71]()

### Optimizer Configuration

All trainers use the `OptimizerWithWarmupSchedule` class which combines:
- Adam/AdamW optimization with configurable learning rate and weight decay
- Learning rate scheduler support
- Linear warmup for stable training start

```python
# Example optimizer configuration
optim = OptimizerWithWarmupSchedule(
    accelerator,
    get_optimizer(model.parameters(), lr=3e-4, wd=0.),
    scheduler=scheduler,
    scheduler_kwargs=scheduler_kwargs,
    warmup_steps=1000
)
```

Sources: [audiolm_pytorch/trainer.py:165-209](), [audiolm_pytorch/optimizer.py:1-37]()

### Multi-GPU Training

All trainers leverage Hugging Face's Accelerator for distributed training across multiple GPUs. This enables:

- Automatic handling of distributed data parallelism
- Synchronized gradient updates
- Multi-GPU support with minimal code changes

```mermaid
flowchart LR
    subgraph "Multi-GPU Training"
        direction TB
        Init["`accelerate config`"] --> Launch["`accelerate launch train.py`"]
        Launch --> DistTraining["Distributed Training"]
    end
    
    subgraph "Trainer Implementation"
        AcceleratorSetup["Initialize Accelerator"] --> PrepareModels["Prepare models, optimizers, dataloaders"]
        PrepareModels --> GradAccum["Gradient accumulation with no_sync()"]
        GradAccum --> SyncGrads["Synchronized gradient update"]
        SyncGrads --> WaitForEveryone["Wait for all processes"]
    end
    
    DistTraining --> AcceleratorSetup
```

Sources: [audiolm_pytorch/trainer.py:266-280](), [audiolm_pytorch/trainer.py:396-401](), [README.md:346-358]()

## SoundStream Training

The `SoundStreamTrainer` manages the training of the SoundStream audio codec, which tokenizes raw audio into discrete codes.

### Key Components

```mermaid
classDiagram
    class "SoundStreamTrainer" {
        - soundstream: SoundStream
        - num_train_steps: int
        - batch_size: int
        - optim: OptimizerWithWarmupSchedule
        - discr_optim: OptimizerWithWarmupSchedule
        - use_ema: bool
        - ema_soundstream: EMA
        + train_step()
        + train()
        + save()
        + load()
    }
    
    class "SoundStream" {
        - encoder
        - decoder
        - vector_quantizer
        - discriminators
        - stft_discriminator
        + forward()
        + tokenize()
        + decode_from_codebook_indices()
    }
    
    SoundStreamTrainer --> SoundStream : trains
```

Sources: [audiolm_pytorch/trainer.py:212-214]()

### Training Process

The SoundStream training process involves training both the generator (encoder-decoder) and discriminators in an adversarial setup:

```mermaid
flowchart TB
    subgraph "SoundStream Training Step"
        Audio["Raw Audio"] --> Generator["Generator Update"]
        Generator --> |"Reconstruction Loss\nAdversarial Loss\nFeature Loss\nCommitment Loss"| GenLoss["Generator Loss"]
        
        Audio --> Discriminator["Discriminator Update"]
        Discriminator --> |"Multi-scale Discriminator Loss\nSTFT Discriminator Loss"| DiscrLoss["Discriminator Loss"]
        
        subgraph "Post Step"
            Update["Update EMA Model"] 
            SaveResults["Save Audio Samples"]
            SaveModel["Save Checkpoint"]
        end
    end
```

Sources: [audiolm_pytorch/trainer.py:555-705]()

Key parameters for SoundStream training:
- `soundstream`: The SoundStream model to train
- `num_train_steps`: Total number of training steps
- `batch_size`: Batch size for training
- `grad_accum_every`: Number of steps to accumulate gradients
- `lr`: Learning rate (typically 2e-4)
- `use_ema`: Whether to use exponential moving average for model weights
- `apply_grad_penalty_every`: How often to apply gradient penalty to discriminators

Sources: [audiolm_pytorch/trainer.py:214-257]()

## Semantic Transformer Training

The `SemanticTransformerTrainer` handles training of the semantic transformer, which models high-level semantic information from audio.

### Key Components

```mermaid
classDiagram
    class "SemanticTransformerTrainer" {
        - transformer: SemanticTransformer
        - wav2vec: FeatureExtractor
        - train_wrapper: SemanticTransformerWrapper
        - audio_conditioner: AudioConditionerBase
        + train_step()
        + train()
        + save()
        + load()
        + generate()
    }
    
    class "SemanticTransformerWrapper" {
        - wav2vec: FeatureExtractor
        - transformer: SemanticTransformer
        - audio_conditioner: AudioConditionerBase
        + forward()
        + generate()
    }
    
    class "FeatureExtractor" {
        + get_semantic_tokens()
    }
    
    SemanticTransformerTrainer --> "SemanticTransformerWrapper" : uses
    "SemanticTransformerWrapper" --> "FeatureExtractor" : uses
```

Sources: [audiolm_pytorch/trainer.py:717-719](), [audiolm_pytorch/trainer.py:765-769]()

### Training Process

The Semantic Transformer training process:

```mermaid
flowchart TB
    subgraph "Semantic Transformer Training Step"
        Audio["Raw Audio"] --> Extract["Extract Semantic Tokens\n(via HubertWithKmeans/VQWav2Vec)"]
        Extract --> SemanticTokens["Semantic Tokens"]
        
        OptionalText["Optional Text Input"] --> TextEmbed["Text Embedding\n(if has_condition=True)"]
        
        SemanticTokens --> TrainTransformer["Train Transformer\n(Autoregressive Language Model)"]
        TextEmbed --> TrainTransformer
        
        TrainTransformer --> |"Cross Entropy Loss"| Loss["Language Modeling Loss"]
        
        subgraph "Post Step"
            ValidateLoss["Validate on Holdout Set"]
            SaveModel["Save Checkpoint"]
        end
    end
```

Sources: [audiolm_pytorch/trainer.py:927-997]()

Key parameters for Semantic Transformer training:
- `transformer`: The SemanticTransformer model to train
- `wav2vec`: The feature extractor (HubertWithKmeans or FairseqVQWav2Vec)
- `audio_conditioner`: Optional text conditioner
- `num_train_steps`: Total number of training steps
- `batch_size`: Batch size for training
- `grad_accum_every`: Number of steps to accumulate gradients
- `lr`: Learning rate (typically 3e-4)

Sources: [audiolm_pytorch/trainer.py:719-748]()

## Coarse Transformer Training

The `CoarseTransformerTrainer` handles training of the coarse transformer, which generates coarse acoustic tokens conditioned on semantic tokens.

### Key Components

```mermaid
classDiagram
    class "CoarseTransformerTrainer" {
        - transformer: CoarseTransformer
        - codec: SoundStream/EncodecWrapper
        - wav2vec: FeatureExtractor
        - train_wrapper: CoarseTransformerWrapper
        - audio_conditioner: AudioConditionerBase
        + train_step()
        + train()
        + save()
        + load()
        + generate()
    }
    
    class "CoarseTransformerWrapper" {
        - codec: SoundStream/EncodecWrapper
        - wav2vec: FeatureExtractor
        - transformer: CoarseTransformer
        - audio_conditioner: AudioConditionerBase
        + forward()
        + generate()
    }
    
    CoarseTransformerTrainer --> "CoarseTransformerWrapper" : uses
    "CoarseTransformerWrapper" --> "FeatureExtractor" : uses
    "CoarseTransformerWrapper" --> "SoundStream/EncodecWrapper" : uses
```

Sources: [audiolm_pytorch/trainer.py:1012-1016](), [audiolm_pytorch/trainer.py:1062-1067]()

### Training Process

The Coarse Transformer training process:

```mermaid
flowchart TB
    subgraph "Coarse Transformer Training Step"
        Audio["Raw Audio"] --> Extract["Extract Semantic Tokens\n(via HubertWithKmeans/VQWav2Vec)"]
        Audio --> CodecExtract["Extract Audio Tokens\n(via SoundStream/Encodec)"]
        
        Extract --> SemanticTokens["Semantic Tokens"]
        CodecExtract --> CoarseTokens["Coarse Audio Tokens"]
        
        OptionalText["Optional Text Input"] --> TextEmbed["Text Embedding\n(if has_condition=True)"]
        
        SemanticTokens --> TrainTransformer["Train Transformer\n(Coarse tokens conditioned on Semantic tokens)"]
        TextEmbed --> TrainTransformer
        CoarseTokens --> |"Target"| TrainTransformer
        
        TrainTransformer --> |"Cross Entropy Loss"| Loss["Coarse Modeling Loss"]
        
        subgraph "Post Step"
            ValidateLoss["Validate on Holdout Set"]
            SaveModel["Save Checkpoint"]
        end
    end
```

Sources: [audiolm_pytorch/trainer.py:1222-1300]()

Key parameters for Coarse Transformer training:
- `transformer`: The CoarseTransformer model to train
- `codec`: The audio codec (SoundStream or EncodecWrapper)
- `wav2vec`: The feature extractor (HubertWithKmeans or FairseqVQWav2Vec)
- `audio_conditioner`: Optional text conditioner
- `num_train_steps`: Total number of training steps
- `batch_size`: Batch size for training
- `grad_accum_every`: Number of steps to accumulate gradients
- `lr`: Learning rate (typically 3e-4)

Sources: [audiolm_pytorch/trainer.py:1014-1043]()

## Fine Transformer Training

The `FineTransformerTrainer` handles training of the fine transformer, which generates fine acoustic tokens conditioned on coarse tokens.

### Key Components

```mermaid
classDiagram
    class "FineTransformerTrainer" {
        - transformer: FineTransformer
        - codec: SoundStream/EncodecWrapper
        - train_wrapper: FineTransformerWrapper
        - audio_conditioner: AudioConditionerBase
        + train_step()
        + train()
        + save()
        + load()
        + generate()
    }
    
    class "FineTransformerWrapper" {
        - codec: SoundStream/EncodecWrapper
        - transformer: FineTransformer
        - audio_conditioner: AudioConditionerBase
        + forward()
        + generate()
    }
    
    FineTransformerTrainer --> "FineTransformerWrapper" : uses
    "FineTransformerWrapper" --> "SoundStream/EncodecWrapper" : uses
```

Sources: [audiolm_pytorch/trainer.py:1312-1317](), [audiolm_pytorch/trainer.py:1362-1366]()

### Training Process

The Fine Transformer training process:

```mermaid
flowchart TB
    subgraph "Fine Transformer Training Step"
        Audio["Raw Audio"] --> CodecExtract["Extract Audio Tokens\n(via SoundStream/Encodec)"]
        
        CodecExtract --> CoarseTokens["Coarse Audio Tokens"]
        CodecExtract --> FineTokens["Fine Audio Tokens"]
        
        OptionalText["Optional Text Input"] --> TextEmbed["Text Embedding\n(if has_condition=True)"]
        
        CoarseTokens --> TrainTransformer["Train Transformer\n(Fine tokens conditioned on Coarse tokens)"]
        TextEmbed --> TrainTransformer
        FineTokens --> |"Target"| TrainTransformer
        
        TrainTransformer --> |"Cross Entropy Loss"| Loss["Fine Modeling Loss"]
        
        subgraph "Post Step"
            ValidateLoss["Validate on Holdout Set"]
            SaveModel["Save Checkpoint"]
        end
    end
```

Sources: [audiolm_pytorch/trainer.py:1526-1597]()

Key parameters for Fine Transformer training:
- `transformer`: The FineTransformer model to train
- `codec`: The audio codec (SoundStream or EncodecWrapper)
- `audio_conditioner`: Optional text conditioner
- `num_train_steps`: Total number of training steps
- `batch_size`: Batch size for training
- `grad_accum_every`: Number of steps to accumulate gradients
- `lr`: Learning rate (typically 3e-4)

Sources: [audiolm_pytorch/trainer.py:1315-1343]()

## Data Handling and Processing

All trainers include data handling capabilities for loading and preprocessing audio data:

```mermaid
flowchart LR
    subgraph "Data Processing Pipeline"
        AudioFolder["Audio Files\nin Folder"] --> SoundDataset["SoundDataset"]
        SoundDataset --> DataLoader["DataLoader"]
        DataLoader --> DLIter["Cycle Iterator"]
        
        CustomDataset["Custom Dataset"] --> DataLoader
        
        DLIter --> Training["Training Step"]
        
        subgraph "Data Processing"
            Resampling["Resampling to Target Hz"]
            Truncation["Length Truncation"]
            Padding["Padding to Multiple of\nseq_len_multiple_of"]
        end
        
        SoundDataset --> Resampling
        SoundDataset --> Truncation
        SoundDataset --> Padding
    end
```

Sources: [audiolm_pytorch/trainer.py:353-358](), [audiolm_pytorch/trainer.py:796-801](), [audiolm_pytorch/trainer.py:1095-1103](), [audiolm_pytorch/trainer.py:1394-1399]()

Key data handling parameters:
- `folder`: Path to folder with audio files
- `dataset`: Custom dataset (alternative to folder)
- `valid_frac`: Fraction of dataset to use for validation
- `data_max_length`: Maximum audio length in samples
- `data_max_length_seconds`: Maximum audio length in seconds

Each trainer handles dataset creation and resampling appropriate to its specific component:
- `SoundStreamTrainer` uses audio at the codec's target sample rate
- `SemanticTransformerTrainer` uses audio at the feature extractor's sample rate
- `CoarseTransformerTrainer` needs two versions of the audio (for feature extractor and codec)
- `FineTransformerTrainer` uses audio at the codec's target sample rate

## Checkpointing and Logging

All trainers implement similar checkpointing and logging mechanisms:

### Model Saving and Loading

The trainers provide consistent methods for saving and loading model checkpoints:

```python
# Example save/load pattern
trainer.save('/path/to/checkpoint.pt')
trainer.load('/path/to/checkpoint.pt')
```

Key checkpoint fields include:
- Model state dictionary
- Optimizer state
- Version information
- Additional trainer-specific states

Sources: [audiolm_pytorch/trainer.py:447-463](), [audiolm_pytorch/trainer.py:862-868](), [audiolm_pytorch/trainer.py:1162-1171](), [audiolm_pytorch/trainer.py:1462-1468]()

### Training Monitoring and Logging

All trainers support logging with Weights & Biases for tracking experiments:

```mermaid
flowchart LR
    subgraph "Training Monitoring"
        Trainer["Trainer"] --> |"logs metrics"| Accelerator["Accelerator"]
        Accelerator --> |"forwards to"| WandB["Weights & Biases"]
        
        Trainer --> |"saves checkpoints"| Checkpoints["Model Checkpoints"]
        WandB --> |"tracks"| Checkpoints
    end
```

Sources: [audiolm_pytorch/trainer.py:521-537](), [audiolm_pytorch/trainer.py:910-926](), [audiolm_pytorch/trainer.py:1189-1204](), [audiolm_pytorch/trainer.py:1486-1501]()

## Text-Conditioned Training

All transformer trainers support text conditioning via the `audio_conditioner` parameter, which enables text-to-audio capabilities:

```mermaid
flowchart LR
    subgraph "Text-Conditioned Training"
        Text["Text Input"] --> TextEncoder["T5 Text Encoder"]
        TextEncoder --> TextEmbeddings["Text Embeddings"]
        
        TextEmbeddings --> |"conditions"| SemTransformer["SemanticTransformer"]
        TextEmbeddings --> |"conditions"| CoarseTransformer["CoarseTransformer"]
        TextEmbeddings --> |"conditions"| FineTransformer["FineTransformer"]
        
        Dataset["Text-Audio Dataset"] --> |"provides\ntext-audio pairs"| Training["Transformer Training"]
    end
```

Sources: [README.md:283-341](), [audiolm_pytorch/trainer.py:726](), [audiolm_pytorch/trainer.py:1019](), [audiolm_pytorch/trainer.py:1321]()

Key points for text-conditioned training:
- Requires setting `has_condition=True` on transformers
- Can use different conditioning strategies:
  - Cross-attention on text embeddings
  - Self-attention prefix (as in VALL-E)
- Supports classifier-free guidance during generation

To train with text conditioning, provide a dataset that returns both audio and text captions. The framework automatically detects and routes text inputs to the appropriate conditioner.

---

# Page: Data Processing

# Data Processing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [audiolm_pytorch/data.py](audiolm_pytorch/data.py)
- [audiolm_pytorch/utils.py](audiolm_pytorch/utils.py)

</details>



This document details the audio data loading, preprocessing, and batching mechanisms used in the AudioLM-PyTorch system. Data processing is a critical component in the training pipeline, responsible for preparing raw audio files for use by the various model trainers.

For information about the overall training pipeline and trainers, see [Training Pipeline](#3.1).

## Overview of Data Processing in AudioLM

AudioLM's data processing pipeline transforms raw audio files into properly formatted tensors that can be efficiently batched and fed to the training components. The pipeline handles multiple audio formats, resampling, duration normalization, and other preprocessing steps needed to create consistent training data.

```mermaid
flowchart TD
    subgraph "Data Processing Pipeline"
        AudioFiles["Audio Files\n(.wav, .flac, .mp3, .webm)"] --> |"load via torchaudio"| RawAudio["Raw Audio Tensors"]
        RawAudio --> |"convert to mono\nif needed"| MonoAudio["Mono Audio"]
        MonoAudio --> |"resample"| ResampledAudio["Resampled Audio"]
        ResampledAudio --> |"truncate/pad"| FixedLengthAudio["Fixed Length Audio"]
        FixedLengthAudio --> |"curtail to multiple"| ProcessedAudio["Processed Audio"]
    end

    subgraph "Batching"
        ProcessedAudio --> |"collate function"| Batches["Batched Tensors"]
        Batches --> |"pad or curtail"| FinalBatches["Final Training Batches"]
    end

    FinalBatches --> SoundStreamTrainer["SoundStreamTrainer"]
    FinalBatches --> SemanticTrainer["SemanticTransformerTrainer"]
    FinalBatches --> CoarseTrainer["CoarseTransformerTrainer"]
    FinalBatches --> FineTrainer["FineTransformerTrainer"]
```

Sources: [audiolm_pytorch/data.py:35-126]()

## Sound Dataset

The `SoundDataset` class is the primary component responsible for loading and preprocessing audio files from a directory. It inherits from PyTorch's `Dataset` class and provides the following functionality:

- Loading audio files with multiple supported formats (.wav, .flac, .mp3, .webm)
- Converting multi-channel audio to mono
- Resampling to one or multiple target sample rates
- Truncating or padding audio to specific lengths
- Ensuring sequence lengths are multiples of specific values

### Key Parameters

| Parameter | Type | Description |
|-----------|------|-------------|
| `folder` | `str` or `Path` | Directory containing audio files |
| `target_sample_hz` | `int` or `Tuple[int, ...]` | Target sample rate(s) for resampling |
| `exts` | `List[str]` | Supported file extensions (default: ['flac', 'wav', 'mp3', 'webm']) |
| `max_length` | `int` or `None` | Maximum length of audio (in samples) |
| `seq_len_multiple_of` | `int` or `Tuple[int, ...]` or `None` | Ensures sequence lengths are multiples of these values |

Sources: [audiolm_pytorch/data.py:35-44]()

### Audio Preprocessing Steps

```mermaid
sequenceDiagram
    participant File as "Audio File"
    participant Dataset as "SoundDataset"
    participant Output as "Processed Output"
    
    File->>Dataset: Load audio using torchaudio
    
    activate Dataset
    Note over Dataset: Check if file is empty
    
    alt Multi-channel audio
        Dataset->>Dataset: Convert to mono
    end
    
    Dataset->>Dataset: Resample to maximum target frequency
    
    alt max_length is set
        alt audio_length > max_length
            Dataset->>Dataset: Randomly crop audio
        else audio_length < max_length
            Dataset->>Dataset: Pad with zeros
        end
    end
    
    alt Multiple target_sample_hz
        Dataset->>Dataset: Create tuple of differently resampled versions
    end
    
    loop For each resampled version
        alt seq_len_multiple_of is set
            Dataset->>Dataset: Curtail to multiple of specified value
        end
    end
    
    Dataset->>Output: Return single tensor or tuple of tensors
    deactivate Dataset
```

Sources: [audiolm_pytorch/data.py:69-126]()

### Implementation Details

The dataset implementation handles several edge cases:

1. **Multi-channel to Mono Conversion**: If an audio file has multiple channels, they are averaged to create a mono signal
   ```python
   if data.shape[0] > 1:
       # the audio has more than 1 channel, convert to mono
       data = reduce(data, 'c ... -> 1 ...', 'mean')
   ```

2. **Multiple Target Sample Rates**: The dataset supports outputting the same audio at different sample rates by first resampling to the highest rate, then downsampling as needed
   ```python
   data_tuple = tuple(resample(d, sample_hz, target_sample_hz) for d, target_sample_hz in zip(data, self.target_sample_hz))
   ```

3. **Sequence Length Alignment**: Ensures audio sequences have lengths that are multiples of specified values, which is important for some models (e.g., transformers with specific positional encoding)
   ```python
   if exists(seq_len_multiple_of):
       data = curtail_to_multiple(data, seq_len_multiple_of)
   ```

Sources: [audiolm_pytorch/data.py:76-114](), [audiolm_pytorch/utils.py:8-12]()

## Batching and Collation

The AudioLM data processing pipeline provides specialized collation functions for batching audio samples, which handle variable-length sequences and multiple output tensors.

### Collation Functions

Two main collation strategies are provided:

1. **Pad to Longest**: Pads all samples in a batch to match the length of the longest sample
2. **Curtail to Shortest**: Truncates all samples to match the length of the shortest sample

```mermaid
flowchart LR
    subgraph "Input Sequences"
        direction TB
        Seq1["Sequence 1\n(length=10000)"]
        Seq2["Sequence 2\n(length=12000)"]
        Seq3["Sequence 3\n(length=8000)"]
    end

    subgraph "Pad to Longest"
        direction TB
        PSeq1["Sequence 1\n(padded to 12000)"]
        PSeq2["Sequence 2\n(length=12000)"]
        PSeq3["Sequence 3\n(padded to 12000)"]
    end

    subgraph "Curtail to Shortest"
        direction TB
        CSeq1["Sequence 1\n(truncated to 8000)"]
        CSeq2["Sequence 2\n(truncated to 8000)"]
        CSeq3["Sequence 3\n(length=8000)"]
    end

    Seq1 --> PSeq1
    Seq2 --> PSeq2
    Seq3 --> PSeq3

    Seq1 --> CSeq1
    Seq2 --> CSeq2
    Seq3 --> CSeq3
```

Sources: [audiolm_pytorch/data.py:152-160]()

### Support for Multiple Tensors

The collation functions are wrapped with a decorator (`collate_one_or_multiple_tensors`) that handles both single tensors and tuples of tensors. This is important when the dataset returns multiple resampled versions of the same audio:

```python
@collate_one_or_multiple_tensors
def pad_to_longest_fn(data):
    return pad_sequence(data, batch_first=True)

@collate_one_or_multiple_tensors
def curtail_to_shortest_collate(data):
    min_len = min(*[datum.shape[0] for datum in data])
    data = [datum[:min_len] for datum in data]
    return torch.stack(data)
```

Sources: [audiolm_pytorch/data.py:130-160]()

### DataLoader Helper

The library provides a convenience function to create DataLoaders with the appropriate collation strategy:

```python
def get_dataloader(ds, pad_to_longest=True, **kwargs):
    collate_fn = pad_to_longest_fn if pad_to_longest else curtail_to_shortest_collate
    return DataLoader(ds, collate_fn=collate_fn, **kwargs)
```

This simplifies the creation of DataLoaders with consistent behavior across different parts of the training pipeline.

Sources: [audiolm_pytorch/data.py:162-164]()

## Integration with Training Pipeline

The data processing components integrate with the training pipeline by providing properly formatted batches to each trainer. The relationship between the data processing and training components is shown below:

```mermaid
classDiagram
    class SoundDataset {
        +folder: Path
        +target_sample_hz: int or Tuple[int]
        +max_length: int or None
        +seq_len_multiple_of: int or Tuple[int] or None
        +__getitem__(idx): tensor or tuple
        +__len__(): int
    }
    
    class get_dataloader {
        <<function>>
        +ds: Dataset
        +pad_to_longest: bool
        +kwargs: dict
        +return: DataLoader
    }
    
    class pad_to_longest_fn {
        <<function>>
    }
    
    class curtail_to_shortest_collate {
        <<function>>
    }
    
    class TrainerBase {
        <<abstract>>
        +dataset_fields_used(): list
        +create_dataloader(dataset): DataLoader
    }
    
    class SemanticTransformerTrainer {
        +create_dataloader(dataset): DataLoader
    }
    
    class CoarseTransformerTrainer {
        +create_dataloader(dataset): DataLoader
    }
    
    class FineTransformerTrainer {
        +create_dataloader(dataset): DataLoader
    }
    
    class SoundStreamTrainer {
        +create_dataloader(dataset): DataLoader
    }
    
    SoundDataset --> get_dataloader: provides dataset
    get_dataloader --> pad_to_longest_fn: uses if pad_to_longest=True
    get_dataloader --> curtail_to_shortest_collate: uses if pad_to_longest=False
    
    TrainerBase <|-- SemanticTransformerTrainer
    TrainerBase <|-- CoarseTransformerTrainer
    TrainerBase <|-- FineTransformerTrainer
    TrainerBase <|-- SoundStreamTrainer
    
    get_dataloader --> TrainerBase: provides DataLoader
```

Each trainer in the AudioLM system uses the data processing components to:

1. Create a `SoundDataset` instance with appropriate parameters
2. Configure a DataLoader with the proper collation function
3. Use the batched data for training their respective models

The flexible design of the data processing system allows each trainer to request audio at different sample rates or with different sequence length requirements while maintaining consistent preprocessing behavior.

Sources: [audiolm_pytorch/data.py:35-164]()

## Best Practices for Using the Data Processing System

When using AudioLM-PyTorch's data processing system, consider the following guidelines:

1. **Choose appropriate sample rates**: Different components may require different sample rates. For example:
   - SoundStream typically works with higher sample rates (e.g., 44.1kHz)
   - Semantic models might work with lower sample rates (e.g., 16kHz)

2. **Set sequence length constraints**:
   - Use `max_length` to control memory usage during training
   - Use `seq_len_multiple_of` to ensure compatibility with models that have specific sequence length requirements

3. **Select the appropriate collation strategy**:
   - `pad_to_longest=True` (default) maximizes the use of available data but may use more memory
   - `pad_to_longest=False` ensures consistent batch sizes but may discard useful data

4. **Handle multi-channel audio**:
   - The dataset automatically converts multi-channel audio to mono by averaging channels
   - If specialized multi-channel processing is needed, you'll need to extend the dataset class

Sources: [audiolm_pytorch/data.py:35-164]()

---

# Page: Installation and Usage

# Installation and Usage

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [setup.py](setup.py)

</details>



This document provides detailed instructions for installing and using the AudioLM PyTorch implementation. It covers package installation, component setup, model training, and audio generation. For information about the architecture and underlying theory, see [Architecture](#2).

## Installation

AudioLM PyTorch can be installed directly from PyPI using pip:

```bash
pip install audiolm-pytorch
```

This command installs the package and its dependencies as specified in the setup.py file.

Sources: [setup.py:1-49]()

### Dependencies

The package requires several dependencies that are automatically installed:

| Category | Dependencies |
|----------|-------------|
| Core | PyTorch (>=2.1), Torchaudio, Transformers |
| Acceleration | Accelerate (>=0.24.0) |
| Audio Processing | Encodec, Fairseq |
| Attention Mechanisms | gateloop-transformer, hyper-connections, local-attention |
| Vector Quantization | vector-quantize-pytorch (>=1.19.3) |
| Training & Utilities | wandb, pytorch-warmup, tqdm, scikit-learn, beartype |

Sources: [setup.py:21-40]()

## System Components and Usage Flow

The following diagram illustrates the typical workflow for using AudioLM PyTorch, from installation to audio generation:

```mermaid
flowchart TD
    subgraph "Setup"
        Install["pip install audiolm-pytorch"] --> ComponentSetup["Initialize Components"]
    end
    
    subgraph "Components Setup"
        ComponentSetup --> SetupCodec["Setup Audio Codec\n(SoundStream/EncodecWrapper)"]
        ComponentSetup --> SetupFeatureExtractor["Setup Feature Extractor\n(HubertWithKmeans/FairseqVQWav2Vec)"]
    end
    
    subgraph "Training Pipeline"
        SetupCodec --> TrainCodec["Train SoundStream\n(if using SoundStream)"]
        TrainCodec --> TrainSem["Train SemanticTransformer"]
        SetupFeatureExtractor --> TrainSem
        TrainSem --> TrainCoarse["Train CoarseTransformer"]
        TrainCodec --> TrainCoarse
        TrainCoarse --> TrainFine["Train FineTransformer"]
        TrainCodec --> TrainFine
    end
    
    subgraph "Generation"
        TrainSem --> InitAudioLM["Initialize AudioLM"]
        TrainCoarse --> InitAudioLM
        TrainFine --> InitAudioLM
        SetupFeatureExtractor --> InitAudioLM
        SetupCodec --> InitAudioLM
        InitAudioLM --> GenerateAudio["Generate Audio\n(with or without conditioning)"]
    end
```

Sources: [README.md:45-276]()

## Audio Codecs

AudioLM requires an audio codec to convert between raw audio and discrete tokens. You have two options:

### Using EncodecWrapper (Pre-trained Codec)

The EncodecWrapper provides a quick way to start with a pre-trained 24kHz Encodec model:

```python
from audiolm_pytorch import EncodecWrapper
encodec = EncodecWrapper()
```

Sources: [README.md:56-60]()

### Training a SoundStream Model

For a custom codec more aligned with the original AudioLM paper, you can train your own SoundStream model:

```mermaid
classDiagram
    class SoundStream {
        +codebook_size
        +rq_num_quantizers
        +rq_groups
        +use_lookup_free_quantizer
        +use_finite_scalar_quantizer
        +attn_window_size
        +attn_depth
        +tokenize()
        +decode_from_codebook_indices()
    }
    
    class SoundStreamTrainer {
        +soundstream
        +folder
        +batch_size
        +grad_accum_every
        +data_max_length_seconds
        +num_train_steps
        +train()
        +wandb_tracker()
    }
    
    SoundStreamTrainer --> SoundStream : "trains"
```

SoundStream configuration parameters:

| Parameter | Description | Default Value |
|-----------|-------------|---------------|
| codebook_size | Size of the codebook | 4096 |
| rq_num_quantizers | Number of quantizers for residual vector quantization | 8 |
| rq_groups | Number of groups for multi-headed RVQ | 2 |
| use_lookup_free_quantizer | Whether to use residual lookup free quantization | True |
| attn_window_size | Local attention receptive field at bottleneck | 128 |
| attn_depth | Number of local attention transformer blocks | 2 |

After training, SoundStream can be loaded and used as a tokenizer for audio:

```python
# Load from a checkpoint
soundstream = SoundStream.init_and_load_from('./path/to/checkpoint.pt')

# Tokenize audio
audio = torch.randn(1, 512 * 320)
codes = soundstream.tokenize(audio)

# Decode tokens back to audio
recon_audio = soundstream.decode_from_codebook_indices(codes)
```

Sources: [README.md:62-132]()

## Feature Extractors

Feature extractors convert raw audio into semantic tokens for the Semantic Transformer. AudioLM PyTorch offers two options:

### HubertWithKmeans

Uses a pre-trained HuBERT model with k-means clustering to extract semantic representations:

```python
wav2vec = HubertWithKmeans(
    checkpoint_path = './hubert/hubert_base_ls960.pt',
    kmeans_path = './hubert/hubert_base_ls960_L9_km500.bin'
)
```

### FairseqVQWav2Vec

An alternative feature extractor built on the VQ-Wav2Vec model.

Sources: [README.md:158-167]()

## Training Hierarchical Transformers

AudioLM uses a hierarchical approach with three transformer models that need to be trained separately:

```mermaid
flowchart LR
    subgraph "Input Processing"
        Audio["Raw Audio"] --> FeatureExtractor["HubertWithKmeans/\nFairseqVQWav2Vec"]
        Audio --> Codec["SoundStream/\nEncodecWrapper"]
        FeatureExtractor --> SemTokens["Semantic Tokens"]
        Codec --> CodecTokens["Audio Codec Tokens"]
    end
    
    subgraph "Hierarchical Generation"
        SemTokens --> SemanticTransformer
        SemanticTransformer --> GenSemTokens["Generated\nSemantic Tokens"]
        GenSemTokens --> CoarseTransformer
        CoarseTransformer --> CoarseTokens["Coarse\nAcoustic Tokens"]
        CoarseTokens --> FineTransformer
        FineTransformer --> FineTokens["Fine\nAcoustic Tokens"]
        FineTokens --> CodecDecoder["Codec Decoder"]
        CodecDecoder --> GeneratedAudio["Generated Audio"]
    end
    
    subgraph "Text Conditioning"
        Text["Text Input"] --> T5Encoder["T5 Text Encoder"]
        T5Encoder --> |"conditions"| SemanticTransformer
        T5Encoder --> |"conditions"| CoarseTransformer
        T5Encoder --> |"conditions"| FineTransformer
    end
    
    CodecTokens --> |"train"| CoarseTransformer
    CodecTokens --> |"train"| FineTransformer
```

Sources: [README.md:156-251]()

### Semantic Transformer

The Semantic Transformer captures high-level content and meaning from audio.

```python
semantic_transformer = SemanticTransformer(
    num_semantic_tokens = wav2vec.codebook_size,
    dim = 1024,
    depth = 6,
    flash_attn = True
)

trainer = SemanticTransformerTrainer(
    transformer = semantic_transformer,
    wav2vec = wav2vec,
    folder = '/path/to/audio/files',
    batch_size = 1,
    data_max_length = 320 * 32,
    num_train_steps = 1_000_000
)

trainer.train()
```

Key parameters:
- `num_semantic_tokens`: Should match the codebook size of the feature extractor
- `dim`: Embedding dimension (default: 1024)
- `depth`: Number of transformer layers (default: 6)
- `flash_attn`: Whether to use flash attention for faster computation (default: True)

Sources: [README.md:156-186]()

### Coarse Transformer

The Coarse Transformer models the overall acoustic structure based on the semantic tokens:

```python
coarse_transformer = CoarseTransformer(
    num_semantic_tokens = wav2vec.codebook_size,
    codebook_size = 1024,
    num_coarse_quantizers = 3,
    dim = 512,
    depth = 6,
    flash_attn = True
)

trainer = CoarseTransformerTrainer(
    transformer = coarse_transformer,
    codec = soundstream,
    wav2vec = wav2vec,
    folder = '/path/to/audio/files',
    batch_size = 1,
    data_max_length = 320 * 32,
    num_train_steps = 1_000_000
)

trainer.train()
```

Key parameters:
- `num_semantic_tokens`: Should match the codebook size of the feature extractor
- `codebook_size`: Size of the codec's codebook
- `num_coarse_quantizers`: Number of coarse quantizers in the codec
- `dim`: Embedding dimension (default: 512)
- `depth`: Number of transformer layers (default: 6)

Sources: [README.md:190-222]()

### Fine Transformer

The Fine Transformer adds acoustic details and fidelity to the coarse structure:

```python
fine_transformer = FineTransformer(
    num_coarse_quantizers = 3,
    num_fine_quantizers = 5,
    codebook_size = 1024,
    dim = 512,
    depth = 6,
    flash_attn = True
)

trainer = FineTransformerTrainer(
    transformer = fine_transformer,
    codec = soundstream,
    folder = '/path/to/audio/files',
    batch_size = 1,
    data_max_length = 320 * 32,
    num_train_steps = 1_000_000
)

trainer.train()
```

Key parameters:
- `num_coarse_quantizers`: Number of coarse quantizers in the codec
- `num_fine_quantizers`: Number of fine quantizers in the codec
- `codebook_size`: Size of the codec's codebook
- `dim`: Embedding dimension (default: 512)
- `depth`: Number of transformer layers (default: 6)

Sources: [README.md:226-251]()

## Audio Generation

After training all components, you can use the AudioLM class to generate audio:

```python
from audiolm_pytorch import AudioLM

audiolm = AudioLM(
    wav2vec = wav2vec,
    codec = soundstream,
    semantic_transformer = semantic_transformer,
    coarse_transformer = coarse_transformer,
    fine_transformer = fine_transformer
)
```

### Generation Modes

AudioLM supports three modes of generation:

1. **Unconditional Generation**:
   ```python
   generated_wav = audiolm(batch_size = 1)
   ```

2. **Generation with Priming**:
   ```python
   generated_wav_with_prime = audiolm(prime_wave = torch.randn(1, 320 * 8))
   ```

3. **Text-Conditioned Generation**:
   ```python
   generated_wav_with_text = audiolm(text = ['chirping of birds and the distant echos of bells'])
   ```

Sources: [README.md:254-276]()

## Text-Conditioned Audio Synthesis

To enable text conditioning, configure the transformers with the appropriate parameters:

```python
semantic_transformer = SemanticTransformer(
    num_semantic_tokens = 500,
    dim = 1024,
    depth = 6,
    has_condition = True,               # Enable text conditioning
    cond_as_self_attn_prefix = True     # Use prefix to self-attention
)
```

You'll need to provide a dataset that includes both audio and corresponding text descriptions. The framework will automatically detect and route the text into the transformer.

Sources: [README.md:282-341]()

## Multi-GPU Training

All trainer classes use Hugging Face's Accelerator, supporting multi-GPU training with minimal code changes:

```bash
# Configure accelerate (run once)
accelerate config

# Launch training
accelerate launch train.py
```

The configuration process will guide you through setting up distributed training parameters. After configuration, you can launch your training script with the `accelerate launch` command.

Sources: [README.md:345-358]()

## Weights & Biases Integration

To track your training progress with Weights & Biases:

1. Set `use_wandb_tracking = True` in the trainer constructor
2. Wrap the `train()` call with the `wandb_tracker` context manager:

```python
trainer = SoundStreamTrainer(
    soundstream,
    ...,
    use_wandb_tracking = True
)

# Wrap .train() with contextmanager
with trainer.wandb_tracker(project = 'soundstream', run = 'baseline'):
    trainer.train()
```

Sources: [README.md:134-148]()

For detailed instructions on training specific models, see [Training Models](#4.1). For more information on generating audio with trained models, see [Generating Audio](#4.2).

---

# Page: Training Models

# Training Models

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [audiolm_pytorch/trainer.py](audiolm_pytorch/trainer.py)

</details>



This page provides a comprehensive guide to training the different components of the AudioLM system. The training process follows a hierarchical approach where each model is trained separately and then combined for inference. For information about generating audio with trained models, see [Generating Audio](#4.2).

## Training Pipeline Overview

The AudioLM training pipeline consists of multiple stages that must be trained in sequence:

1. **SoundStream/Encodec Training** - First, train the neural audio codec that converts raw audio to discrete tokens and back
2. **Semantic Transformer Training** - Train the model that captures high-level semantic content
3. **Coarse Transformer Training** - Train the model that handles coarse acoustic information
4. **Fine Transformer Training** - Train the model that captures fine acoustic details

Each stage has its own dedicated trainer class which handles data loading, optimization, checkpointing, logging, and evaluation.

```mermaid
flowchart TD
    subgraph "Training Pipeline"
        direction LR
        AudioData["Audio Dataset"] --> |"1. Codec Training"| SoundStreamTrainer
        AudioData --> |"2. Semantic Training"| SemanticTrainer["SemanticTransformerTrainer"]
        AudioData --> |"3. Coarse Training"| CoarseTrainer["CoarseTransformerTrainer"]
        AudioData --> |"4. Fine Training"| FineTrainer["FineTransformerTrainer"]
        
        SoundStreamTrainer --> |produces| TrainedCodec["Trained SoundStream/Encodec"]
        SemanticTrainer --> |produces| TrainedSemantic["Trained Semantic Transformer"]
        CoarseTrainer --> |produces| TrainedCoarse["Trained Coarse Transformer"]
        FineTrainer --> |produces| TrainedFine["Trained Fine Transformer"]
        
        TrainedCodec --> |used by| CoarseTrainer
        TrainedCodec --> |used by| FineTrainer
        
        HubertKmeans["HubertWithKmeans/\nFairseqVQWav2Vec"] --> |used by| SemanticTrainer
        HubertKmeans --> |used by| CoarseTrainer
        
        TrainedSemantic --> |optional| CoarseTrainer
        TrainedCoarse --> |optional| FineTrainer
    end
```

Sources: [audiolm_pytorch/trainer.py:212-706](), [audiolm_pytorch/trainer.py:717-1005](), [audiolm_pytorch/trainer.py:1010-1308](), [audiolm_pytorch/trainer.py:1312-1605]()

## Common Training Features

All trainer classes in AudioLM-PyTorch share common functionality:

### Shared Training Features

- **🤗 Accelerator Integration** - Built-in distributed training support
- **Gradient Accumulation** - Flexible batch sizes through gradient accumulation
- **Automatic Checkpointing** - Regular model saving at specified intervals
- **Validation** - Automatic validation on a separate dataset
- **Weights & Biases Integration** - Optional experiment tracking
- **EMA Support** - Exponential moving average model for more stable results (SoundStream only)

```mermaid
classDiagram
    class BaseTrainer {
        +accelerator: Accelerator
        +device: torch.device
        +steps: int
        +num_train_steps: int
        +batch_size: int
        +grad_accum_every: int
        +optim: Optimizer
        +max_grad_norm: float
        +results_folder: Path
        +dl_iter: Iterator
        +valid_dl_iter: Iterator
        +train_step(): dict
        +train(): None
        +save(path): None
        +load(path): None
        +print(msg): None
    }
    
    class SoundStreamTrainer {
        +soundstream: SoundStream
        +ema_soundstream: EMA
        +discr_optim: Optimizer
        +train_step(): dict
    }
    
    class SemanticTransformerTrainer {
        +wav2vec: HubertWithKmeans/FairseqVQWav2Vec
        +transformer: SemanticTransformer
        +train_wrapper: SemanticTransformerWrapper
        +audio_conditioner: AudioConditionerBase
        +train_step(): dict
        +generate(): Tensor
    }
    
    class CoarseTransformerTrainer {
        +codec: SoundStream/EncodecWrapper
        +wav2vec: HubertWithKmeans/FairseqVQWav2Vec
        +transformer: CoarseTransformer
        +train_wrapper: CoarseTransformerWrapper
        +audio_conditioner: AudioConditionerBase
        +train_step(): dict
        +generate(): Tensor
    }
    
    class FineTransformerTrainer {
        +codec: SoundStream/EncodecWrapper
        +transformer: FineTransformer
        +train_wrapper: FineTransformerWrapper
        +audio_conditioner: AudioConditionerBase
        +train_step(): dict
        +generate(): Tensor
    }
    
    BaseTrainer <|-- SoundStreamTrainer
    BaseTrainer <|-- SemanticTransformerTrainer
    BaseTrainer <|-- CoarseTransformerTrainer
    BaseTrainer <|-- FineTransformerTrainer
```

Sources: [audiolm_pytorch/trainer.py:212-1605]()

## Training SoundStream

The first component to train is the audio codec. You can either use a pre-trained Encodec model or train your own SoundStream codec.

### Using Pre-trained Encodec

For faster experimentation, you can use the pre-trained Encodec model:

```python
from audiolm_pytorch import EncodecWrapper
encodec = EncodecWrapper()
```

This provides a 24kHz audio codec without requiring training.

### Training SoundStream

For training a custom SoundStream model:

```python
from audiolm_pytorch import SoundStream, SoundStreamTrainer

soundstream = SoundStream(
    codebook_size = 4096,
    rq_num_quantizers = 8,
    rq_groups = 2,
    use_lookup_free_quantizer = True,
    attn_window_size = 128,
    attn_depth = 2
)

trainer = SoundStreamTrainer(
    soundstream,
    folder = '/path/to/audio/files',
    batch_size = 4,
    grad_accum_every = 8,  # effective batch size of 32
    data_max_length_seconds = 2,  # train on 2 second audio
    num_train_steps = 1_000_000,
    use_wandb_tracking = True  # optional W&B tracking
).cuda()

trainer.train()
```

SoundStream training involves both reconstruction and adversarial losses, with multiple discriminators that operate at different scales.

```mermaid
flowchart TD
    subgraph "SoundStream Training"
        AudioInput["Raw Audio Input"] --> Encoder["SoundStream Encoder"]
        Encoder --> VQ["Vector Quantizer"]
        VQ --> Codes["Quantized Codes"]
        Codes --> Decoder["SoundStream Decoder"]
        Decoder --> Reconstruction["Audio Reconstruction"]
        
        AudioInput --> |"Real"| DiscriminatorMultiScale["Multiscale\nDiscriminators"]
        AudioInput --> |"Real"| DiscriminatorSTFT["STFT\nDiscriminator"]
        
        Reconstruction --> |"Fake"| DiscriminatorMultiScale
        Reconstruction --> |"Fake"| DiscriminatorSTFT
        
        DiscriminatorMultiScale --> |"Adversarial Loss"| TotalLoss
        DiscriminatorSTFT --> |"Adversarial Loss"| TotalLoss
        
        Reconstruction --> |"Compare"| AudioInput
        CompareLoss["Reconstruction Loss"] --> TotalLoss["Total Loss"]
        
        VQ --> |"Commitment Loss"| TotalLoss
    end
```

Sources: [audiolm_pytorch/trainer.py:212-706](), [README.md:63-114]()

### Key SoundStream Training Parameters

| Parameter | Description | Default |
|-----------|-------------|---------|
| `batch_size` | Number of audio samples per batch | Required |
| `grad_accum_every` | Gradient accumulation steps for larger effective batch size | Required |
| `data_max_length_seconds` | Maximum audio duration in seconds | Required |
| `lr` | Learning rate | 2e-4 |
| `wd` | Weight decay | 0 |
| `warmup_steps` | Number of warm-up steps | 1000 |
| `max_grad_norm` | Maximum gradient norm for clipping | 0.5 |
| `apply_grad_penalty_every` | Interval for applying gradient penalty | 4 |
| `use_ema` | Whether to use exponential moving average | True |
| `ema_beta` | Beta parameter for EMA | 0.995 |
| `ema_update_after_step` | Start EMA updates after N steps | 500 |
| `ema_update_every` | Update EMA every N steps | 10 |

Sources: [audiolm_pytorch/trainer.py:214-256]()

## Training the Semantic Transformer

The Semantic Transformer captures high-level semantic content from audio. It requires a pre-trained feature extractor like HubertWithKmeans or FairseqVQWav2Vec.

```python
import torch
from audiolm_pytorch import HubertWithKmeans, SemanticTransformer, SemanticTransformerTrainer

wav2vec = HubertWithKmeans(
    checkpoint_path = './hubert/hubert_base_ls960.pt',
    kmeans_path = './hubert/hubert_base_ls960_L9_km500.bin'
)

semantic_transformer = SemanticTransformer(
    num_semantic_tokens = wav2vec.codebook_size,
    dim = 1024,
    depth = 6,
    flash_attn = True
)

trainer = SemanticTransformerTrainer(
    transformer = semantic_transformer,
    wav2vec = wav2vec,
    folder ='/path/to/audio/files',
    batch_size = 1,
    data_max_length = 320 * 32,
    num_train_steps = 1_000_000
)

trainer.train()
```

```mermaid
flowchart LR
    subgraph "Semantic Transformer Training"
        AudioInput["Raw Audio Input"] --> Wav2Vec["HubertWithKmeans/\nFairseqVQWav2Vec"]
        Wav2Vec --> |"Semantic Tokens"| TokenExtractor["Extract + Unique Consecutive"]
        TokenExtractor --> |"Processed Tokens"| TransformerWrapper["SemanticTransformerWrapper"]
        
        OptionalText["Optional Text\nConditioning"] -.-> TransformerWrapper
        
        TransformerWrapper --> |"Next Token\nPrediction"| Loss["Cross-Entropy Loss"]
    end
```

Sources: [audiolm_pytorch/trainer.py:717-1005](), [README.md:156-187]()

### Text-Conditioned Semantic Transformer Training

For text-to-audio capabilities, you can train with text conditioning:

```python
semantic_transformer = SemanticTransformer(
    num_semantic_tokens = 500,
    dim = 1024,
    depth = 6,
    has_condition = True,
    cond_as_self_attn_prefix = True
)

# Custom dataset that returns both audio and text captions
dataset = MyTextAudioDataset()

trainer = SemanticTransformerTrainer(
    transformer = semantic_transformer,
    wav2vec = wav2vec,
    dataset = dataset,
    batch_size = 4,
    grad_accum_every = 8,
    data_max_length = 320 * 32,
    num_train_steps = 1_000_000
)
```

Sources: [README.md:284-340]()

## Training the Coarse Transformer

The Coarse Transformer models the coarse acoustic tokens produced by the audio codec. It requires both a pre-trained feature extractor and a trained audio codec.

```python
import torch
from audiolm_pytorch import HubertWithKmeans, SoundStream, CoarseTransformer, CoarseTransformerTrainer

wav2vec = HubertWithKmeans(
    checkpoint_path = './hubert/hubert_base_ls960.pt',
    kmeans_path = './hubert/hubert_base_ls960_L9_km500.bin'
)

soundstream = SoundStream.init_and_load_from('/path/to/trained/soundstream.pt')

coarse_transformer = CoarseTransformer(
    num_semantic_tokens = wav2vec.codebook_size,
    codebook_size = 1024,
    num_coarse_quantizers = 3,
    dim = 512,
    depth = 6,
    flash_attn = True
)

trainer = CoarseTransformerTrainer(
    transformer = coarse_transformer,
    codec = soundstream,
    wav2vec = wav2vec,
    folder = '/path/to/audio/files',
    batch_size = 1,
    data_max_length = 320 * 32,
    num_train_steps = 1_000_000
)

trainer.train()
```

```mermaid
flowchart LR
    subgraph "Coarse Transformer Training"
        AudioInput["Raw Audio\nInput"] --> |"Semantic Extraction"| Wav2Vec["HubertWithKmeans/\nFairseqVQWav2Vec"]
        AudioInput --> |"Tokenize"| Codec["SoundStream/\nEncodecWrapper"]
        
        Wav2Vec --> |"Semantic Tokens"| SemanticProcessor["Extract + Unique\nConsecutive"]
        Codec --> |"Acoustic Tokens"| CoarseTokens["Extract Coarse\nTokens"]
        
        SemanticProcessor --> |"Conditioning"| TransformerWrapper["CoarseTransformerWrapper"]
        CoarseTokens --> |"Target Tokens"| TransformerWrapper
        
        OptionalText["Optional Text\nConditioning"] -.-> TransformerWrapper
        
        TransformerWrapper --> |"Next Token\nPrediction"| Loss["Cross-Entropy Loss"]
    end
```

Sources: [audiolm_pytorch/trainer.py:1010-1308](), [README.md:190-222]()

## Training the Fine Transformer

The Fine Transformer models the fine acoustic details. It requires a trained audio codec and works with the coarse acoustic tokens to predict fine acoustic tokens.

```python
import torch
from audiolm_pytorch import SoundStream, FineTransformer, FineTransformerTrainer

soundstream = SoundStream.init_and_load_from('/path/to/trained/soundstream.pt')

fine_transformer = FineTransformer(
    num_coarse_quantizers = 3,
    num_fine_quantizers = 5,
    codebook_size = 1024,
    dim = 512,
    depth = 6,
    flash_attn = True
)

trainer = FineTransformerTrainer(
    transformer = fine_transformer,
    codec = soundstream,
    folder = '/path/to/audio/files',
    batch_size = 1,
    data_max_length = 320 * 32,
    num_train_steps = 1_000_000
)

trainer.train()
```

```mermaid
flowchart LR
    subgraph "Fine Transformer Training"
        AudioInput["Raw Audio\nInput"] --> |"Tokenize"| Codec["SoundStream/\nEncodecWrapper"]
        
        Codec --> |"Extract Coarse\nTokens"| CoarseTokens["Coarse Acoustic\nTokens"]
        Codec --> |"Extract Fine\nTokens"| FineTokens["Fine Acoustic\nTokens"] 
        
        CoarseTokens --> |"Conditioning"| TransformerWrapper["FineTransformerWrapper"]
        FineTokens --> |"Target Tokens"| TransformerWrapper
        
        OptionalText["Optional Text\nConditioning"] -.-> TransformerWrapper
        
        TransformerWrapper --> |"Next Token\nPrediction"| Loss["Cross-Entropy Loss"]
    end
```

Sources: [audiolm_pytorch/trainer.py:1312-1605](), [README.md:225-251]()

## Multi-GPU Training

All trainer classes in AudioLM-PyTorch support distributed training via 🤗 Accelerator. To leverage multi-GPU training:

1. Create a configuration file:
```bash
accelerate config
```

2. Launch your training script with:
```bash
accelerate launch train.py
```

The configuration wizard will guide you through setting up distributed training options. No code changes are required in your training script.

```mermaid
flowchart TD
    subgraph "Distributed Training Process"
        direction LR
        Config["accelerate config"] --> |creates| ConfigFile[".config file"]
        ConfigFile --> AccelerateLaunch["accelerate launch train.py"]
        
        AccelerateLaunch --> |"Spawns"| GPU1["GPU 1 Process"]
        AccelerateLaunch --> |"Spawns"| GPU2["GPU 2 Process"]
        AccelerateLaunch --> |"Spawns"| GPUn["GPU n Process"]
        
        GPU1 --> |"Synchronize Gradients"| AllReduce["All-Reduce Operation"]
        GPU2 --> |"Synchronize Gradients"| AllReduce
        GPUn --> |"Synchronize Gradients"| AllReduce
        
        AllReduce --> |"Update Model"| GPU1
        AllReduce --> |"Update Model"| GPU2
        AllReduce --> |"Update Model"| GPUn
    end
```

Sources: [README.md:346-358]()

## Weights & Biases Integration

For experiment tracking, all trainers support Weights & Biases integration:

```python
trainer = SoundStreamTrainer(
    soundstream,
    folder = '/path/to/audio/files',
    batch_size = 4,
    grad_accum_every = 8,
    use_wandb_tracking = True  # Enable W&B tracking
)

# Wrap training with contextmanager
with trainer.wandb_tracker(project = 'soundstream', run = 'baseline'):
    trainer.train()
```

This integration provides:
- Loss tracking over time
- Training and validation metrics
- Model checkpoint saving
- Audio sample logging

Sources: [audiolm_pytorch/trainer.py:521-537](), [README.md:134-148]()

## Training Workflow Example

Below is an example of the complete training workflow for AudioLM:

```mermaid
flowchart TB
    subgraph "Complete Training Workflow"
        direction TB
        AudioDataset["Audio Dataset"] --> |"1. Train"| SoundStreamTrainer
        AudioDataset --> |"2. Train"| SemanticTransformerTrainer
        AudioDataset --> |"3. Train"| CoarseTransformerTrainer
        AudioDataset --> |"4. Train"| FineTransformerTrainer
        
        SoundStreamTrainer --> |"Produces"| TrainedSoundStream["Trained SoundStream/Encodec"]
        SemanticTransformerTrainer --> |"Produces"| TrainedSemantic["Trained Semantic Transformer"]
        CoarseTransformerTrainer --> |"Produces"| TrainedCoarse["Trained Coarse Transformer"]
        FineTransformerTrainer --> |"Produces"| TrainedFine["Trained Fine Transformer"]
        
        TrainedSoundStream --> |"Used by"| CoarseTransformerTrainer
        TrainedSoundStream --> |"Used by"| FineTransformerTrainer
        
        HubertKmeans["Pre-trained HubertWithKmeans/\nFairseqVQWav2Vec"] --> |"Used by"| SemanticTransformerTrainer
        HubertKmeans --> |"Used by"| CoarseTransformerTrainer
        
        TrainedSoundStream & TrainedSemantic & TrainedCoarse & TrainedFine --> AudioLM["Fully Trained AudioLM"]
        
        TextCondition["Optional Text\nConditioning"] -.-> SemanticTransformerTrainer
        TextCondition -.-> CoarseTransformerTrainer
        TextCondition -.-> FineTransformerTrainer
    end
```

Sources: [README.md:254-277]()

## Key Training Parameters

Here are important training parameters common to all transformer trainers:

| Parameter | Description | Default |
|-----------|-------------|---------|
| `transformer` | The transformer model to train | Required |
| `batch_size` | Number of samples per batch | Required |
| `num_train_steps` | Total number of training steps | Required |
| `folder` | Path to audio files folder | Required if no dataset |
| `dataset` | Custom dataset for training | Required if no folder |
| `data_max_length` | Maximum sequence length in samples | Required |
| `data_max_length_seconds` | Maximum sequence length in seconds | Calculated from sample rate |
| `lr` | Learning rate | 3e-4 |
| `grad_accum_every` | Gradient accumulation steps | 1 |
| `wd` | Weight decay | 0 |
| `max_grad_norm` | Maximum gradient norm for clipping | 0.5 |
| `save_results_every` | Steps between validation runs | 100 |
| `save_model_every` | Steps between model checkpoints | 1000 |
| `results_folder` | Where to save checkpoints and logs | './results' |
| `use_wandb_tracking` | Enable Weights & Biases integration | False |

Sources: [audiolm_pytorch/trainer.py:719-746](), [audiolm_pytorch/trainer.py:1012-1042](), [audiolm_pytorch/trainer.py:1314-1343]()

---

# Page: Generating Audio

# Generating Audio

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [audiolm_pytorch/audiolm_pytorch.py](audiolm_pytorch/audiolm_pytorch.py)

</details>



This page documents how to generate audio using the AudioLM-PyTorch library. It covers the hierarchical audio generation pipeline, various generation options (unconditional, prompted, and text-to-audio), and important parameters for controlling the generation process. For details about training the models, see [Training Models](#4.1).

## The Audio Generation Pipeline

The AudioLM generation pipeline involves three hierarchical layers that progressively generate audio representations at increasing levels of detail:

```mermaid
flowchart TD
    subgraph "Generation Pipeline"
        direction LR
        Optional[("Optional Inputs")] --> |"Prime Audio or Text"| StageOne

        subgraph StageOne["Semantic Generation"]
            SemanticTransformer["SemanticTransformer"] --> |"generates"| SemanticTokens["Semantic Tokens"]
        end

        subgraph StageTwo["Coarse Generation"]
            SemanticTokens --> CoarseTransformer["CoarseTransformer"]
            CoarseTransformer --> |"generates"| CoarseTokens["Coarse Acoustic Tokens"]
        end

        subgraph StageThree["Fine Generation"]
            CoarseTokens --> FineTransformer["FineTransformer"]
            FineTransformer --> |"generates"| FineTokens["Fine Acoustic Tokens"]
        end

        FineTokens --> Decoder["Codec Decoder"]
        Decoder --> Audio["Generated Audio"]
    end
```

Sources: [audiolm_pytorch/audiolm_pytorch.py:2193-2254]()

The generation process follows these steps:

1. **Semantic Generation**: The `SemanticTransformer` generates high-level semantic tokens that capture the content and structure of the audio.
2. **Coarse Generation**: The `CoarseTransformer` takes the semantic tokens and generates coarse acoustic tokens, providing a rough structure of the audio waveform.
3. **Fine Generation**: The `FineTransformer` takes the coarse tokens and generates fine acoustic tokens that add detail and fidelity.
4. **Decoding**: The neural codec (SoundStream or Encodec) decodes the tokens into an audio waveform.

## Using the AudioLM Class

The main interface for generating audio is the `AudioLM` class, which orchestrates the entire generation pipeline.

```mermaid
classDiagram
    class AudioLM {
        +forward(batch_size, text, text_embeds, prime_wave, prime_wave_input_sample_hz, prime_wave_path, max_length, return_coarse_generated_wave, mask_out_generated_fine_tokens)
        -device()
    }
    
    class SemanticTransformerWrapper {
        +generate(max_length, text, text_embeds, prime_wave, prime_wave_input_sample_hz, prime_ids, batch_size, cond_scale, filter_thres, temperature, use_kv_cache, include_eos_in_output)
    }
    
    class CoarseTransformerWrapper {
        +generate(semantic_token_ids, prime_wave, prime_wave_input_sample_hz, prime_coarse_token_ids, text, text_embeds, max_time_steps, cond_scale, filter_thres, temperature, reconstruct_wave, use_kv_cache)
    }
    
    class FineTransformerWrapper {
        +generate(coarse_token_ids, prime_wave, prime_wave_input_sample_hz, prime_fine_token_ids, text, text_embeds, cond_scale, filter_thres, temperature, reconstruct_wave, use_kv_cache, mask_out_generated_fine_tokens)
    }
    
    AudioLM --> SemanticTransformerWrapper: uses
    AudioLM --> CoarseTransformerWrapper: uses
    AudioLM --> FineTransformerWrapper: uses
```

Sources: [audiolm_pytorch/audiolm_pytorch.py:2141-2254]()

### Basic Usage

To generate audio with a trained AudioLM model:

```python
# Simple unconditional generation
generated_wav = audiolm(batch_size=1)

# Generation with a prime (prompt) audio
generated_wav_with_prime = audiolm(
    prime_wave=torch.randn(1, 320 * 8),
    prime_wave_input_sample_hz=16000
)

# Text-to-audio generation
generated_wav_with_text = audiolm(
    text=['chirping of birds and the distant echos of bells']
)
```

Sources: [audiolm_pytorch/audiolm_pytorch.py:2193-2254](), [README.md:267-276]()

### Key Parameters

The main parameters for the `AudioLM.forward` method:

| Parameter | Type | Description |
|-----------|------|-------------|
| `batch_size` | int | Number of audio samples to generate (default: 1) |
| `text` | List[str] or None | Text descriptions for conditioning audio generation |
| `text_embeds` | Tensor or None | Pre-computed text embeddings |
| `prime_wave` | Tensor or None | Audio waveform to use as a prompt |
| `prime_wave_input_sample_hz` | int or None | Sample rate of the prime audio |
| `prime_wave_path` | str or None | Path to an audio file to use as a prompt |
| `max_length` | int | Maximum length of generated semantic tokens (default: 2048) |
| `return_coarse_generated_wave` | bool | Whether to return the audio after coarse generation |
| `mask_out_generated_fine_tokens` | bool | Whether to mask fine tokens where coarse tokens are padded |

Sources: [audiolm_pytorch/audiolm_pytorch.py:2193-2207]()

## Hierarchical Generation Process

The generation process occurs in three distinct stages, each handled by a specialized transformer:

```mermaid
flowchart TD
    subgraph "Detailed Generation Pipeline"
        direction TB
        
        Input["Input (Prime or Text)"] --> SemanticStage
        
        subgraph SemanticStage["Semantic Stage"]
            SemanticEmbed["Extract Embeddings"] --> SemanticAutoregressive["Autoregressive Sampling"]
            SemanticAutoregressive --> |"Token-by-token"| SemanticEOS["Until EOS or max_length"]
        end
        
        SemanticStage --> |"Semantic Tokens"| CoarseStage
        
        subgraph CoarseStage["Coarse Stage"]
            CoarseTransformerInput["Condition on Semantic Tokens"] --> CoarseTimeSteps["Loop Over Time Steps"]
            CoarseTimeSteps --> CoarseQuantizers["Loop Over Quantizers"]
            CoarseQuantizers --> |"Token-by-token"| CoarseLogits["Sample from Filtered Logits"]
        end
        
        CoarseStage --> |"Coarse Tokens"| FineStage
        
        subgraph FineStage["Fine Stage"]
            FineTransformerInput["Condition on Coarse Tokens"] --> FineTimeSteps["Loop Over Time Steps"]
            FineTimeSteps --> FineQuantizers["Loop Over Quantizers"]
            FineQuantizers --> |"Token-by-token"| FineLogits["Sample from Filtered Logits"]
        end
        
        FineStage --> |"Fine Tokens"| Reconstruction
        Reconstruction["Codec Decoding"] --> Output["Audio Waveform"]
    end
```

Sources: [audiolm_pytorch/audiolm_pytorch.py:1372-1426](), [audiolm_pytorch/audiolm_pytorch.py:1569-1742](), [audiolm_pytorch/audiolm_pytorch.py:1856-2038]()

### Semantic Token Generation

The `SemanticTransformerWrapper.generate` method handles the generation of semantic tokens:

1. If a prime wave is provided, it's converted to semantic tokens using the feature extractor (HubertWithKmeans or FairseqVQWav2Vec)
2. Tokens are generated autoregressively using the `SemanticTransformer`
3. At each step, logits are filtered using top-k sampling and a temperature parameter
4. Generation continues until an end-of-sequence token is generated or the maximum length is reached

Sources: [audiolm_pytorch/audiolm_pytorch.py:1372-1511]()

### Coarse Token Generation

The `CoarseTransformerWrapper.generate` method generates coarse acoustic tokens:

1. Takes semantic tokens as input, along with optional prime audio or coarse tokens
2. Generates tokens for each time step and each coarse quantizer in sequence
3. Uses the same filtering and sampling approach as the semantic generation
4. Optionally reconstructs an audio waveform using only the coarse tokens

Sources: [audiolm_pytorch/audiolm_pytorch.py:1569-1742]()

### Fine Token Generation

The `FineTransformerWrapper.generate` method generates fine acoustic tokens:

1. Takes coarse tokens as input, along with optional prime audio or fine tokens
2. Follows the same time step and quantizer loop structure as coarse generation
3. The combined coarse and fine tokens provide a complete representation of the audio
4. These tokens are then decoded by the codec to produce the final audio waveform

Sources: [audiolm_pytorch/audiolm_pytorch.py:1856-2038]()

## Text-to-Audio Generation

AudioLM-PyTorch supports text-conditioned audio generation, which allows generating audio based on text descriptions:

```mermaid
flowchart LR
    subgraph "Text-to-Audio Pipeline"
        direction TB
        
        Text["Text Input"] --> |"T5 Encoder"| TextEmbeds["Text Embeddings"]
        
        TextEmbeds --> |"condition"| SemanticTransformer["SemanticTransformer"]
        TextEmbeds --> |"condition"| CoarseTransformer["CoarseTransformer"]
        TextEmbeds --> |"condition"| FineTransformer["FineTransformer"]
        
        SemanticTransformer --> |"semantic tokens"| CoarseTransformer
        CoarseTransformer --> |"coarse tokens"| FineTransformer
        FineTransformer --> |"fine tokens"| AudioDecoder["Codec Decoder"]
        
        AudioDecoder --> Audio["Generated Audio"]
    end
```

Sources: [audiolm_pytorch/audiolm_pytorch.py:564-622](), [audiolm_pytorch/audiolm_pytorch.py:727-816](), [audiolm_pytorch/audiolm_pytorch.py:993-1078]()

### Conditioning Mechanisms

Text conditioning is implemented through two different mechanisms:

1. **Cross-Attention**: The text embeddings are used in cross-attention layers (default)
2. **Self-Attention Prefix**: The text embeddings can be used as a prefix in the self-attention mechanism (`cond_as_self_attn_prefix=True`)

Text is encoded using the T5 text encoder to create embeddings that condition all three transformers.

Sources: [audiolm_pytorch/audiolm_pytorch.py:575-578](), [audiolm_pytorch/audiolm_pytorch.py:738-741](), [audiolm_pytorch/audiolm_pytorch.py:1004-1007]()

### Classifier-Free Guidance

AudioLM-PyTorch implements classifier-free guidance for text conditioning, which allows controlling the influence of the text on the generated audio:

1. The model generates two sets of logits - one with text conditioning and one without
2. The final logits are computed as: `unconditional_logits + (conditional_logits - unconditional_logits) * cond_scale`
3. Higher `cond_scale` values increase the influence of the text conditioning

Sources: [audiolm_pytorch/audiolm_pytorch.py:640-668](), [audiolm_pytorch/audiolm_pytorch.py:818-855](), [audiolm_pytorch/audiolm_pytorch.py:1097-1134]()

## Advanced Generation Parameters

### Sampling Parameters

Several parameters control the sampling process:

| Parameter | Description |
|-----------|-------------|
| `cond_scale` | Controls the strength of text conditioning (default: 3.0) |
| `filter_thres` | Threshold for top-k filtering (default: 0.9) |
| `temperature` | Controls randomness in sampling (higher = more random) (default: 1.0) |
| `use_kv_cache` | Whether to use key-value caching for faster generation (default: True) |

Sources: [audiolm_pytorch/audiolm_pytorch.py:1413-1424](), [audiolm_pytorch/audiolm_pytorch.py:1610-1624](), [audiolm_pytorch/audiolm_pytorch.py:1897-1913]()

### Prompting Options

Different ways to provide a prompt for the generation:

1. **Prime Wave**: Raw audio waveform to use as a starting point
2. **Prime Wave Path**: Path to an audio file to use as a starting point
3. **Prime IDs**: Pre-computed token IDs to use as a starting point

The model will automatically extract the features and tokens needed from the prime audio.

Sources: [audiolm_pytorch/audiolm_pytorch.py:2202-2225]()

## Implementation Details

### Sampling and Filtering

The sampling process uses temperature-controlled Gumbel sampling with top-k filtering:

1. For each position, the model outputs logits for all possible tokens
2. Top-k filtering keeps only the most likely tokens based on `filter_thres`
3. Gumbel noise is added to introduce randomness controlled by `temperature`
4. The token with the highest logit after filtering and noise is selected

Sources: [audiolm_pytorch/audiolm_pytorch.py:97-116]()

### Key-Value Caching

To speed up generation, the models use key-value caching:

1. During generation, the attention computations from previous steps are cached
2. For each new token, only the computations for the new token need to be performed
3. This significantly improves performance for long sequences

Sources: [audiolm_pytorch/audiolm_pytorch.py:362-371](), [audiolm_pytorch/audiolm_pytorch.py:467-496]()

## Usage Examples

### Basic Unconditional Generation

```python
from audiolm_pytorch import AudioLM, HubertWithKmeans, SoundStream, SemanticTransformer, CoarseTransformer, FineTransformer

# Instantiate components
wav2vec = HubertWithKmeans(...)
soundstream = SoundStream(...)
semantic_transformer = SemanticTransformer(...)
coarse_transformer = CoarseTransformer(...)
fine_transformer = FineTransformer(...)

# Create AudioLM instance
audiolm = AudioLM(
    wav2vec=wav2vec,
    codec=soundstream,
    semantic_transformer=semantic_transformer,
    coarse_transformer=coarse_transformer,
    fine_transformer=fine_transformer
)

# Generate audio
generated_wav = audiolm(batch_size=1, max_length=1024)
```

Sources: [audiolm_pytorch/audiolm_pytorch.py:2193-2254](), [README.md:257-268]()

### Text-to-Audio Generation

```python
# Generate audio from text description
generated_wav = audiolm(
    text=['chirping of birds and the distant echos of bells'],
    batch_size=1,
    max_length=2048
)

# Generate with stronger text conditioning
generated_wav_strong_cond = audiolm.semantic.generate(
    text=['heavy rain with thunder in the background'],
    cond_scale=5.0,  # Stronger conditioning
    temperature=0.8,  # Slightly lower temperature for less randomness
    filter_thres=0.95  # More strict filtering
)
```

Sources: [audiolm_pytorch/audiolm_pytorch.py:2193-2254](), [README.md:274-276]()

### Generation with Audio Prompt

```python
import torchaudio

# Load audio prompt from file
prime_wave, sample_rate = torchaudio.load('path/to/audio_prompt.wav')

# Generate continuation from the prompt
generated_continuation = audiolm(
    prime_wave=prime_wave,
    prime_wave_input_sample_hz=sample_rate,
    max_length=4096
)

# Alternatively, provide just the path
generated_continuation = audiolm(
    prime_wave_path='path/to/audio_prompt.wav',
    max_length=4096
)
```

Sources: [audiolm_pytorch/audiolm_pytorch.py:2200-2225](), [README.md:270-272]()

---

# Page: Technical Details

# Technical Details

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [audiolm_pytorch/attend.py](audiolm_pytorch/attend.py)
- [audiolm_pytorch/audiolm_pytorch.py](audiolm_pytorch/audiolm_pytorch.py)

</details>



This document provides in-depth technical information about the implementation of AudioLM in PyTorch. It covers the internal architecture, optimization techniques, attention mechanisms, and other specialized components that enable efficient audio generation. For higher-level architecture overview, see [Architecture](#2), and for training information, see [Training System](#3).

## Core Transformer Architecture

At the heart of AudioLM-PyTorch is a specialized transformer implementation with several optimizations for audio generation. The base `Transformer` class implements a standard transformer architecture with self-attention, optional cross-attention, and feed-forward networks, but includes several enhancements for audio modeling.

```mermaid
classDiagram
    class Transformer {
        +dim: int
        +depth: int
        +heads: int
        +cross_attend: bool
        +rel_pos_bias: RelativePositionBias
        +layers: nn.ModuleList
        +grad_shrink(): function
        +forward(): function
    }
    
    class Attention {
        +heads: int
        +causal: bool
        +flash: bool
        +to_q: Linear
        +to_kv: Linear
        +attend: Attend
        +forward(): function
    }
    
    class Attend {
        +dropout: float
        +causal: bool
        +flash: bool
        +flash_attn(): function
        +forward(): function
    }
    
    class FeedForward {
        +LayerNorm
        +Linear
        +GEGLU
        +LayerNorm
        +Dropout
        +Linear
    }
    
    class RelativePositionBias {
        +net: ModuleList
        +forward(): function
    }
    
    Transformer --> Attention: "Contains"
    Transformer --> FeedForward: "Contains"
    Transformer --> RelativePositionBias: "Optional"
    Attention --> Attend: "Uses"
```

Sources: [audiolm_pytorch/audiolm_pytorch.py:410-560](), [audiolm_pytorch/audiolm_pytorch.py:264-406](), [audiolm_pytorch/attend.py:35-146]()

### Attention Implementation

The attention mechanism supports several specialized features:

1. **Flash Attention**: Optimized attention computation for modern GPUs
2. **Relative Position Bias**: Learnable position embeddings for better sequence modeling
3. **Value Residual Learning**: Accumulating value vectors across layers to improve gradient flow
4. **Causal Masking**: For autoregressive generation
5. **KV Caching**: For efficient incremental decoding

```mermaid
flowchart TD
    subgraph "Attention Mechanism"
        direction LR
        Input[/"Input Embeddings"/] --> QKV["Q, K, V Projection"]
        QKV --> ATT["Attention Computation"]
        ATT --> OUT["Output Projection"]
        
        subgraph "Attention Variants"
            FA["Flash Attention\n(CUDA Optimized)"]
            SA["Standard Attention\n(with optimizations)"]
        end
        
        ATT -- "if flash=True" --> FA
        ATT -- "if flash=False" --> SA
        
        FA --> OUT
        SA --> OUT
        
        KVC["KV Cache"] -- "Past Keys/Values" --> ATT
        ATT -- "Store Keys/Values" --> KVC
        
        PB["Position Bias"] -- "Add to Attention Scores" --> ATT
    end
    
    Output[/"Output Embeddings"/] --> Input
```

Sources: [audiolm_pytorch/attend.py:35-146](), [audiolm_pytorch/audiolm_pytorch.py:264-406]()

The `Attend` class implements two different attention computation paths:

1. **Flash Attention Path**: Uses PyTorch's `scaled_dot_product_attention` with CUDA optimizations
2. **Standard Path**: Uses traditional einsum-based attention with explicit causal masking

Flash attention is automatically selected based on hardware capability and PyTorch version:

```
- A100 GPUs use flash attention with specific optimizations
- Other GPUs use math or memory-efficient variants
- CPU uses appropriate configuration for CPU computation
```

Sources: [audiolm_pytorch/attend.py:51-67]()

### Performance Optimizations

Several techniques are employed to improve training stability and generation performance:

1. **Gradient Shrinking**: Reduces instability in attention networks
   ```python
   # From CogView paper, adopted by GLM 130B LLM
   x = self.grad_shrink(x)  # Reduces gradient magnitude
   ```

2. **Layernorm Implementation**: Bias-less LayerNorm for stability
   ```python
   # Bias-less layernorm used in more recent T5s, PaLM
   class LayerNorm(nn.Module):
       def __init__(self, dim):
           super().__init__()
           self.gamma = nn.Parameter(torch.ones(dim))
           self.register_buffer("beta", torch.zeros(dim))
   ```

3. **Value Residual Learning**: Saves value vectors across layers to improve gradient flow
   ```python
   # Value vectors are accumulated across layers
   if self.add_value_residual:
       self_attn_value_residual = default(self_attn_value_residual, values)
   ```

4. **Hyper Connections**: Multiple residual streams for better representation learning
   ```python
   # Multi-stream residual connections
   init_hyper_conn, self.expand_streams, self.reduce_streams = get_init_and_expand_reduce_stream_functions(
       num_residual_streams, disable = num_residual_streams == 1
   )
   ```

Sources: [audiolm_pytorch/audiolm_pytorch.py:476-479](), [audiolm_pytorch/audiolm_pytorch.py:191-198](), [audiolm_pytorch/audiolm_pytorch.py:534-535](), [audiolm_pytorch/audiolm_pytorch.py:446-446]()

## Hierarchical Transformer Architecture

The AudioLM model employs three specialized transformer layers for hierarchical audio generation. Each transformer has a specific role and architecture differences.

```mermaid
flowchart TD
    subgraph "Hierarchical Transformer Structure"
        direction TB
        Semantic["SemanticTransformer\n- num_semantic_tokens\n- has_condition"]
        Coarse["CoarseTransformer\n- num_coarse_quantizers\n- codebook_size"]
        Fine["FineTransformer\n- num_coarse_quantizers\n- num_fine_quantizers"]
        
        Semantic --> |"semantic tokens"| Coarse
        Coarse --> |"coarse acoustic tokens"| Fine
        
        Text["Text Embedding (Optional)"] --> |"condition"| Semantic
        Text --> |"condition"| Coarse
        Text --> |"condition"| Fine
    end
```

Sources: [audiolm_pytorch/audiolm_pytorch.py:564-622](), [audiolm_pytorch/audiolm_pytorch.py:726-816](), [audiolm_pytorch/audiolm_pytorch.py:992-1080]()

### Key Technical Differences

Each transformer specializes in different aspects of audio generation:

| Transformer | Prediction Target | Special Features | Main Technical Differences |
|-------------|-------------------|------------------|----------------------------|
| Semantic | Semantic tokens | Text conditioning, EOS handling | Simpler architecture with direct token prediction |
| Coarse | Coarse acoustic tokens | Cross-attention between semantic and coarse | Custom attention bias for semantic-coarse interaction |
| Fine | Fine acoustic tokens | Acoustic detail modeling | Specialized attention bias for temporal alignment |

Sources: [audiolm_pytorch/audiolm_pytorch.py:564-1080]()

### Attention Bias Engineering

A particularly interesting technical implementation is the custom attention bias mechanism in the `CoarseTransformer` and `FineTransformer` that helps different token types attend to each other properly:

```mermaid
flowchart LR
    subgraph "CoarseTransformer Attention Bias"
        direction TB
        S["Semantic Tokens"] --> AB1["Custom\nCross-Attention\nBias"]
        C["Coarse Tokens"] --> AB1
        AB1 --> A1["Modified\nAttention\nScores"]
    end
    
    subgraph "FineTransformer Attention Bias"
        direction TB
        C2["Coarse Tokens"] --> AB2["Position-wise\nAttention Bias\nMLP"]
        F["Fine Tokens"] --> AB2
        AB2 --> A2["Modified\nAttention\nScores"]
    end
```

Sources: [audiolm_pytorch/audiolm_pytorch.py:926-936](), [audiolm_pytorch/audiolm_pytorch.py:1227-1298]()

## Token Generation Implementation

The generation process uses autoregressive sampling with several optimizations for efficiency and quality.

### Sampling Techniques

```mermaid
flowchart TD
    subgraph "Token Sampling Process"
        direction LR
        L["Transformer\nLogits"] --> TK["Top-k Filtering\n(filter_thres)"]
        TK --> G["Gumbel Sampling\n(temperature)"]
        G --> N["Next Token"]
        N --> C{"EOS Token?"}
        C -- "No" --> L
        C -- "Yes" --> S["Stop Generation"]
    end
```

Sources: [audiolm_pytorch/audiolm_pytorch.py:108-117](), [audiolm_pytorch/audiolm_pytorch.py:1476-1507]()

The implementation includes special handling for:

1. **EOS Token Detection**: 
   ```python
   # Check if all rows have EOS ID
   if all_rows_have_eos_id(sample_semantic_ids, self.eos_id):
       break
   ```

2. **Masking After EOS**: 
   ```python
   # Mask out all tokens after EOS token
   sample_semantic_ids = mask_out_after_eos_id(sample_semantic_ids, self.eos_id, keep_eos=False)
   ```

3. **Unique Consecutive Processing**: For removing repeated tokens in semantic sequence
   ```python
   # Remove consecutive duplicates
   if self.unique_consecutive:
       semantic_token_ids = batch_unique_consecutive(semantic_token_ids, pad_value=self.pad_id)
   ```

Sources: [audiolm_pytorch/audiolm_pytorch.py:119-126](), [audiolm_pytorch/audiolm_pytorch.py:162-164]()

## Classifier-Free Guidance Implementation

Text conditioning uses classifier-free guidance (CFG) for controlling how strongly the text influences generation. The implementation computes both conditioned and unconditioned outputs, then interpolates between them.

```mermaid
flowchart TD
    subgraph "Classifier-Free Guidance"
        direction LR
        I["Input Tokens"] --> C["Conditioned Forward\n(cond_drop_prob=0)"]
        I --> U["Unconditioned Forward\n(cond_drop_prob=1)"]
        
        C --> CL["Conditioned Logits"]
        U --> UL["Unconditioned Logits"]
        
        CL --> S["Scaled Logits\nL = U + (C-U) * scale"]
        UL --> S
        
        S --> N["Sample Next Token"]
    end
```

Sources: [audiolm_pytorch/audiolm_pytorch.py:640-668](), [audiolm_pytorch/audiolm_pytorch.py:818-855](), [audiolm_pytorch/audiolm_pytorch.py:1097-1133]()

The implementation for all three transformers follows a similar pattern:

```python
# For each transformer:
1. Run forward pass with conditioning
2. Run forward pass without conditioning (cond_drop_prob=1)
3. Interpolate: logits = null_logits + (logits - null_logits) * cond_scale
4. Sample from scaled logits
```

The conditioning probability can be controlled during training with `cond_drop_prob`, which determines how often the model sees the conditioning.

Sources: [audiolm_pytorch/audiolm_pytorch.py:640-668]()

## KV Cache Implementation

For efficient autoregressive generation, a key-value cache is implemented to avoid recomputing attention for previously generated tokens.

```mermaid
flowchart LR
    subgraph "KV Cache Mechanism"
        direction TB
        I["New Input\nTokens"] --> FP["Forward Pass"]
        KC["KV Cache\n(Previous Keys/Values)"] --> FP
        FP --> NKC["New KV Cache"]
        FP --> L["Logits"]
        NKC --> KC
        L --> S["Sample Token"]
        S --> I
    end
```

Sources: [audiolm_pytorch/audiolm_pytorch.py:361-370](), [audiolm_pytorch/audiolm_pytorch.py:487-494]()

The KV cache stores the keys and values from previous generation steps, enabling:

1. Only processing new tokens at each step
2. Maintaining context from previous tokens
3. Significantly faster generation

```python
# KV cache is stored and returned from attention
if return_kv_cache:
    kv_cache = torch.stack((k, v))
```

Sources: [audiolm_pytorch/audiolm_pytorch.py:369-370]()

## Technical Handling of Text Conditioning

Text conditioning is implemented using T5 embeddings and supports special conditioning modes:

```mermaid
flowchart TD
    subgraph "Text Conditioning Architecture"
        direction LR
        T["Text Input"] --> T5["T5 Encoder"]
        T5 --> TE["Text Embeddings"]
        TE --> P["Projection Layer"]
        
        P --> |"Cross-attention mode"| CA["Cross Attention\nin Transformer"]
        P --> |"Self-attention prefix mode"| SA["Self Attention\nPrefix"]
        
        C{"Classifier-free\nGuidance"}
        P --> C
        C --> |"cond_scale > 1"| S["Scale between\nconditioned and\nunconditioned"]
    end
```

Sources: [audiolm_pytorch/audiolm_pytorch.py:595-606](), [audiolm_pytorch/audiolm_pytorch.py:607-619](), [audiolm_pytorch/audiolm_pytorch.py:640-668]()

Two conditioning modes are supported:

1. **Cross-Attention Mode**: Text embeddings are used as context in cross-attention layers
2. **Self-Attention Prefix Mode**: Text embeddings are prepended to the sequence for self-attention

The implementation includes careful handling of text masks and conditioning drop probability:

```python
# Conditional masking for classifier-free guidance training
if exists(text_mask) and cond_drop_prob > 0:
    keep_mask = prob_mask_like((b,), 1 - cond_drop_prob, device = device)
    text_mask = rearrange(keep_mask, 'b -> b 1') & text_mask
```

Sources: [audiolm_pytorch/audiolm_pytorch.py:702-704]()

## Special Position Bias for Audio Generation

The fine transformer uses a specialized position bias mechanism to help align coarse and fine acoustic tokens properly.

```mermaid
flowchart TB
    subgraph "Fine Transformer Position Bias"
        direction LR
        CP["Coarse Positions"] --> POS["Position\nCalculation"]
        FP["Fine Positions"] --> POS
        
        CQ["Coarse Quantizer\nOffsets"] --> OFF["Offset\nCalculation"]
        FQ["Fine Quantizer\nOffsets"] --> OFF
        
        POS --> MLP["Position Bias MLP"]
        OFF --> MLP
        
        MLP --> BP["Position Bias\nParameters"]
        BP --> ATT["Attention\nScores"]
    end
```

Sources: [audiolm_pytorch/audiolm_pytorch.py:1227-1298]()

This specialized bias allows the model to understand the relationship between different quantizer positions and time steps in the audio sequence.

## Value Residual Learning

A special optimization technique called value residual learning is implemented to improve gradient flow through the transformer:

```mermaid
flowchart LR
    subgraph "Value Residual Learning"
        direction TB
        V1["Value Vectors\nLayer 1"] --> VR["Value\nResidual"]
        
        VR --> |"contribute to"| V2["Value Vectors\nLayer 2"]
        V2 --> |"update"| VR
        
        VR --> |"contribute to"| V3["Value Vectors\nLayer 3"] 
        V3 --> |"update"| VR
    end
```

Sources: [audiolm_pytorch/audiolm_pytorch.py:534-535](), [audiolm_pytorch/audiolm_pytorch.py:428-428]()

The implementation:

```python
# Store and reuse value vectors across layers
if self.add_value_residual:
    self_attn_value_residual = default(self_attn_value_residual, values)
```

This technique helps the model maintain information across layers and improves gradient flow during training.

Sources: [audiolm_pytorch/audiolm_pytorch.py:534-535]()

## Flash Attention Optimization

The implementation includes sophisticated detection of hardware capabilities to enable Flash Attention when appropriate:

```mermaid
flowchart TD
    subgraph "Flash Attention Selection Logic"
        direction TB
        Start["Initialize Attend"] --> C1{"PyTorch >= 2.0?"}
        C1 -- "No" --> S["Use Standard Attention"]
        C1 -- "Yes" --> C2{"CUDA Available?"}
        C2 -- "No" --> S
        C2 -- "Yes" --> C3{"Is A100 GPU?"}
        C3 -- "Yes" --> FA["Use Flash Attention\n(No math, No mem_efficient)"]
        C3 -- "No" --> ME["Use Math or Mem\nEfficient Attention"]
    end
```

Sources: [audiolm_pytorch/attend.py:50-67]()

The implementation automatically selects the optimal attention computation method based on:

1. PyTorch version (must be ≥ 2.0)
2. CUDA availability
3. Specific GPU architecture (A100 uses different optimizations)

This ensures maximum performance across different hardware configurations.

Sources: [audiolm_pytorch/attend.py:69-96]()

---

# Page: Text Conditioning

# Text Conditioning

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [audiolm_pytorch/audiolm_pytorch.py](audiolm_pytorch/audiolm_pytorch.py)
- [audiolm_pytorch/t5.py](audiolm_pytorch/t5.py)

</details>



This document outlines how text conditioning is implemented within the AudioLM-PyTorch system, enabling the generation of audio guided by natural language descriptions. Text conditioning allows the model to create audio that follows semantic directions specified by text, such as "a woman speaking about the weather" or "piano music with a slow tempo".

## Overview of Text Conditioning System

Text conditioning in AudioLM-PyTorch is implemented using the T5 text encoder combined with conditional generation techniques in each of the three hierarchical transformers. The system allows for text to influence generation at all levels: semantic, coarse, and fine acoustic representations.

```mermaid
flowchart TD
    subgraph "Text Processing"
        Text["Text Input"] --> T5["T5 Encoder"]
        T5 --> TextEmbed["Text Embeddings"]
    end

    subgraph "Text Conditioning Flow"
        TextEmbed --> |"conditions"| S["Semantic Transformer"]
        TextEmbed --> |"conditions"| C["Coarse Transformer"]
        TextEmbed --> |"conditions"| F["Fine Transformer"]
    end

    subgraph "Generation Pipeline"
        S --> |"generates"| ST["Semantic Tokens"]
        ST --> C
        C --> |"generates"| CT["Coarse Acoustic Tokens"]
        CT --> F
        F --> |"generates"| FT["Fine Acoustic Tokens"]
        FT --> Audio["Generated Audio"]
    end

    CFG["Classifier-Free Guidance"] --> |"controls influence"| S
    CFG --> |"controls influence"| C
    CFG --> |"controls influence"| F
```

Sources: [audiolm_pytorch/audiolm_pytorch.py:564-622]()(audiolm_pytorch/audiolm_pytorch.py:564-622), [audiolm_pytorch/audiolm_pytorch.py:726-793]()(audiolm_pytorch/audiolm_pytorch.py:726-793), [audiolm_pytorch/audiolm_pytorch.py:992-1016]()(audiolm_pytorch/audiolm_pytorch.py:992-1016)

## T5 Text Encoder

AudioLM-PyTorch uses a pre-trained T5 encoder model to transform text inputs into embeddings that can condition the audio generation process.

```mermaid
classDiagram
    class t5_encode_text {
        +texts: string or list[string]
        +name: string
        +output_device: device
        ~tokenize_text()
        ~encode_with_T5()
        ~mask_padding_tokens()
        +return: encoded_text
    }

    class get_encoded_dim {
        +name: string
        +return: d_model
    }

    class DEFAULT_T5_NAME {
        "google/t5-v1_1-base"
    }

    t5_encode_text --> DEFAULT_T5_NAME: uses by default
    get_encoded_dim --> DEFAULT_T5_NAME: gets config from
```

The text encoding process involves:

1. Tokenizing the input text using T5's tokenizer
2. Encoding the tokens through the T5 encoder model
3. Masking out padding tokens in the embeddings
4. Returning the encoded text for conditioning

Key parameters:
- `MAX_LENGTH = 256`: Maximum sequence length for text inputs
- Default T5 model: `google/t5-v1_1-base`

Sources: [audiolm_pytorch/t5.py:1-110]()(audiolm_pytorch/t5.py:1-110)

## Integration in Transformer Architecture

Text conditioning is integrated into each transformer module through two main approaches:

### 1. Cross-Attention Mechanism

When `cond_as_self_attn_prefix=False` (default), the transformers use cross-attention to condition on text:

```mermaid
flowchart LR
    subgraph "Transformer"
        SA["Self Attention"] --> FF["Feed Forward"]
        CA["Cross Attention"] --> FF
    end
    
    TextEmbed["Text Embeddings"] --> CA
    Tokens["Audio Tokens"] --> SA
    FF --> Output["Conditioned Output"]
```

The cross-attention mechanism allows the model to selectively attend to different parts of the text embedding while generating audio tokens.

### 2. Self-Attention Prefix Mechanism

When `cond_as_self_attn_prefix=True`, the text is used as a prefix to the self-attention input:

```mermaid
flowchart LR
    TextEmbed["Text Embeddings"] --> |"concatenate as prefix"| CombinedInput["Combined Input"]
    Tokens["Audio Tokens"] --> CombinedInput
    
    subgraph "Transformer"
        SA["Self Attention"] --> FF["Feed Forward"]
    end
    
    CombinedInput --> SA
    FF --> Output["Conditioned Output"]
```

Sources: [audiolm_pytorch/audiolm_pytorch.py:602-618]()(audiolm_pytorch/audiolm_pytorch.py:602-618), [audiolm_pytorch/audiolm_pytorch.py:512-515]()(audiolm_pytorch/audiolm_pytorch.py:512-515)

## Classifier-Free Guidance

AudioLM-PyTorch implements classifier-free guidance to control the influence of text conditioning on the generation process. This approach involves:

```mermaid
flowchart TD
    subgraph "forward_with_cond_scale"
        Input["Model Input"] --> CondForward["Forward with Conditioning"]
        Input --> UncondForward["Forward without Conditioning"]
        
        CondForward --> Logits["Conditioned Logits"]
        UncondForward --> NullLogits["Unconditioned Logits"]
        
        Logits --> Interpolate["Interpolate based on scale"]
        NullLogits --> Interpolate
        Interpolate --> Output["Scaled Output"]
    end
    
    Scale["cond_scale parameter"] --> |"controls strength"| Interpolate
```

Each transformer implements a `forward_with_cond_scale` method that:
1. Runs a forward pass with text conditioning (setting `cond_drop_prob=0`)
2. Runs a forward pass without conditioning (setting `cond_drop_prob=1`)
3. Computes the final output as: `unconditioned + (conditioned - unconditioned) * scale`

Higher `cond_scale` values increase the influence of text conditioning on the generation process.

Sources: [audiolm_pytorch/audiolm_pytorch.py:640-668]()(audiolm_pytorch/audiolm_pytorch.py:640-668), [audiolm_pytorch/audiolm_pytorch.py:818-855]()(audiolm_pytorch/audiolm_pytorch.py:818-855), [audiolm_pytorch/audiolm_pytorch.py:1097-1134]()(audiolm_pytorch/audiolm_pytorch.py:1097-1134)

## Conditioning Dropout during Training

To enable classifier-free guidance, the model needs to be trained with conditioning dropout. This is controlled by the `cond_drop_prob` parameter:

```mermaid
flowchart LR
    Text["Text Input"] --> TextEmbeddings["Text Embeddings"]
    Random["Random Number"] --> Compare["Compare with cond_drop_prob"]
    Compare --> |"drop if > threshold"| CondMask["Conditioning Mask"]
    TextEmbeddings --> |"× mask"| MaskedEmbeddings["Masked Embeddings"]
    MaskedEmbeddings --> Transformer["Transformer"]
```

During training, conditioning is randomly dropped with probability `cond_drop_prob`, teaching the model to generate both with and without conditioning.

Sources: [audiolm_pytorch/audiolm_pytorch.py:700-704]()(audiolm_pytorch/audiolm_pytorch.py:700-704), [audiolm_pytorch/audiolm_pytorch.py:887-892]()(audiolm_pytorch/audiolm_pytorch.py:887-892), [audiolm_pytorch/audiolm_pytorch.py:1165-1169]()(audiolm_pytorch/audiolm_pytorch.py:1165-1169)

## Text Conditioning in Each Hierarchical Level

### Semantic Transformer

```mermaid
classDiagram
    class SemanticTransformer {
        +has_condition: bool
        +embed_text: function
        +proj_text_embed: Linear
        +cond_drop_prob: float
        +forward(): process tokens with conditioning
        +forward_with_cond_scale(): apply CFG
    }
    
    class t5_encode_text {
        +encode text to embeddings
    }
    
    SemanticTransformer --> t5_encode_text: uses to encode text
```

The Semantic Transformer can be conditioned on text to guide the generation of semantic tokens, which represent the high-level content of the audio.

Key parameters:
- `has_condition`: Whether to use text conditioning
- `cond_drop_prob`: Probability of dropping conditioning during training (default: 0.5)
- `t5_name`: Name of the T5 model to use for text encoding

Sources: [audiolm_pytorch/audiolm_pytorch.py:564-622]()(audiolm_pytorch/audiolm_pytorch.py:564-622)

### Coarse Transformer

```mermaid
classDiagram
    class CoarseTransformer {
        +has_condition: bool
        +embed_text: function
        +proj_text_embed: Linear
        +cond_drop_prob: float
        +cross_attn_bias: Parameter
        +forward(): process tokens with conditioning
        +forward_with_cond_scale(): apply CFG
    }
    
    class t5_encode_text {
        +encode text to embeddings
    }
    
    CoarseTransformer --> t5_encode_text: uses to encode text
```

The Coarse Transformer uses text conditioning to guide the generation of coarse acoustic tokens, which determine the overall acoustic structure.

The Coarse Transformer adds an interesting feature: `cross_attn_bias`, a learnable parameter that helps control how the cross-attention mechanism attends to different parts of the text embedding.

Sources: [audiolm_pytorch/audiolm_pytorch.py:726-793]()(audiolm_pytorch/audiolm_pytorch.py:726-793)

### Fine Transformer

```mermaid
classDiagram
    class FineTransformer {
        +has_condition: bool
        +embed_text: function
        +proj_text_embed: Linear
        +cond_drop_prob: float
        +forward(): process tokens with conditioning
        +forward_with_cond_scale(): apply CFG
    }
    
    class t5_encode_text {
        +encode text to embeddings
    }
    
    FineTransformer --> t5_encode_text: uses to encode text
```

The Fine Transformer uses text conditioning to guide the generation of fine acoustic tokens, which add acoustic details and fidelity to the generated audio.

Sources: [audiolm_pytorch/audiolm_pytorch.py:992-1016]()(audiolm_pytorch/audiolm_pytorch.py:992-1016)

## Integrated Text Conditioning in AudioLM

The main `AudioLM` class manages text conditioning across all three levels of the hierarchy:

```mermaid
classDiagram
    class AudioLM {
        +semantic_has_condition: bool
        +coarse_has_condition: bool
        +fine_has_condition: bool
        +needs_text: bool
        +forward(): generate conditioned audio
    }
    
    class SemanticTransformerWrapper {
        +embed_text()
        +generate()
    }
    
    class CoarseTransformerWrapper {
        +generate()
    }
    
    class FineTransformerWrapper {
        +generate()
    }
    
    AudioLM --> SemanticTransformerWrapper: uses for semantic generation
    AudioLM --> CoarseTransformerWrapper: uses for coarse generation
    AudioLM --> FineTransformerWrapper: uses for fine generation
```

When generating audio with text conditioning, the `AudioLM.forward()` method:
1. Checks if any transformer requires text conditioning
2. Processes text with the T5 encoder if needed
3. Passes text embeddings to the appropriate transformers during generation
4. Controls the influence of conditioning with the `cond_scale` parameter

Sources: [audiolm_pytorch/audiolm_pytorch.py:2141-2254]()(audiolm_pytorch/audiolm_pytorch.py:2141-2254)

## Alternative: Audio-Text Conditioning

In addition to pure text conditioning, AudioLM-PyTorch supports audio-text conditioning through the `audio_conditioner` parameter. This allows for conditioning on joint audio-text embeddings, which can be useful for tasks like audio continuation or style transfer.

```mermaid
flowchart LR
    AudioInput["Input Audio"] --> AudioConditioner["AudioConditionerBase"]
    AudioConditioner --> |"text embedding space"| SharedEmbedding["Shared Embedding Space"]
    TextInput["Input Text"] --> T5["T5 Encoder"] 
    T5 --> SharedEmbedding
    SharedEmbedding --> |"conditions"| Transformers["Transformer Models"]
```

When `audio_text_condition=True`, the system can use audio embeddings as conditioning in the same way it uses text embeddings, leveraging a shared embedding space.

Sources: [audiolm_pytorch/audiolm_pytorch.py:577-579]()(audiolm_pytorch/audiolm_pytorch.py:577-579), [audiolm_pytorch/audiolm_pytorch.py:736-738]()(audiolm_pytorch/audiolm_pytorch.py:736-738), [audiolm_pytorch/audiolm_pytorch.py:1019-1022]()(audiolm_pytorch/audiolm_pytorch.py:1019-1022)

## Summary: Text Conditioning Pipeline

The complete text conditioning pipeline in AudioLM-PyTorch can be summarized as follows:

```mermaid
sequenceDiagram
    participant T as Text Input
    participant E as T5 Encoder
    participant S as Semantic Transformer
    participant C as Coarse Transformer
    participant F as Fine Transformer
    participant A as Generated Audio
    
    T->>E: Raw text
    E->>S: Text embeddings
    
    alt Semantic Generation
        S->>S: Apply CFG with text embeddings
        S->>C: Generated semantic tokens
    end
    
    alt Coarse Generation
        E->>C: Text embeddings
        C->>C: Apply CFG with text embeddings
        C->>F: Generated coarse tokens
    end
    
    alt Fine Generation
        E->>F: Text embeddings
        F->>F: Apply CFG with text embeddings
        F->>A: Generated fine tokens
    end
```

The text conditioning system in AudioLM-PyTorch provides a flexible and powerful mechanism for controlling audio generation through natural language, enabling various creative and practical applications.

Sources: [audiolm_pytorch/audiolm_pytorch.py:2195-2254]()(audiolm_pytorch/audiolm_pytorch.py:2195-2254)

---

# Page: Attention Mechanisms

# Attention Mechanisms

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [audiolm_pytorch/attend.py](audiolm_pytorch/attend.py)
- [audiolm_pytorch/audiolm_pytorch.py](audiolm_pytorch/audiolm_pytorch.py)

</details>



This page documents the attention mechanisms used in the AudioLM-PyTorch implementation. Attention forms the core of the transformer architecture that powers the semantic, coarse, and fine modeling components of AudioLM. For information about the overall architecture, see [Architecture](#2).

## Overview of Attention in AudioLM

AudioLM-PyTorch implements several attention mechanisms that enable the model to focus on relevant parts of input sequences. The codebase includes optimized attention implementations with support for features like flash attention, relative positional biases, and custom attention patterns for hierarchical transformers.

```mermaid
flowchart TD
    subgraph "Attention Components"
        Attend["Attend Class"]
        Attention["Attention Module"]
        RelPos["RelativePositionBias"]
        Flash["Flash Attention"]
        Custom["Custom Attention Patterns"]
    end

    subgraph "Transformer Models"
        ST["SemanticTransformer"]
        CT["CoarseTransformer"]
        FT["FineTransformer"]
    end

    Attend --> Attention
    RelPos --> Attention
    Flash --> Attend
    
    Attention --> ST
    Attention --> CT
    Attention --> FT
    
    Custom --> FT
```

Sources: [audiolm_pytorch/attend.py:35-146](), [audiolm_pytorch/audiolm_pytorch.py:264-306](), [audiolm_pytorch/audiolm_pytorch.py:410-560]()

## Core Attention Implementation

The core attention functionality is implemented in two main classes:

1. `Attend` - The low-level attention algorithm
2. `Attention` - High-level multi-head attention module

### The Attend Class

The `Attend` class implements scaled dot-product attention with various optimizations.

```mermaid
classDiagram
    class Attend {
        +dropout: float
        +causal: bool
        +flash: bool
        +mask: Buffer
        +cpu_config: Config
        +cuda_config: Config
        +flash_attn()
        +forward(q, k, v, mask, attn_bias)
    }

    class Config {
        +enable_flash: bool
        +enable_math: bool
        +enable_mem_efficient: bool
    }

    Attend --> Config
```

Key features of the `Attend` class:

- **Flash Attention Support**: Automatically detects hardware capabilities and uses PyTorch 2.0+ flash attention when available
- **Hardware-Specific Optimizations**: Uses different configurations for A100 GPUs vs other hardware
- **Flexible Masking**: Supports both key padding masks and causal masks
- **Attention Bias**: Allows for custom attention biases to modify attention patterns

Sources: [audiolm_pytorch/attend.py:35-146]()

### The Attention Module

The `Attention` class is a higher-level module that wraps `Attend` to implement multi-head attention.

```mermaid
classDiagram
    class Attention {
        +heads: int
        +causal: bool
        +norm: LayerNorm
        +context_norm: LayerNorm
        +to_q: Linear
        +to_kv: Linear
        +to_out: Sequential
        +num_null_kv: int
        +null_kv: Parameter
        +attend: Attend
        +forward()
    }

    class Attend {
        +forward()
    }

    Attention --> Attend
```

Key features of the `Attention` module:

- **Multi-Head Attention**: Splits query, key, and value into multiple heads
- **Context Normalization**: Optional normalization for cross-attention context
- **Null KV**: Optional learnable null key/values that can function as specialized tokens
- **Prefix Context**: Support for conditioning as self-attention prefix
- **KV Caching**: Efficient caching for autoregressive generation
- **Value Residual Learning**: Optional residual connections for values

Sources: [audiolm_pytorch/audiolm_pytorch.py:264-306]()

## Relative Positional Bias

Rather than using absolute positional embeddings, AudioLM-PyTorch implements relative positional bias for attention.

```mermaid
flowchart TD
    subgraph "RelativePositionBias"
        input["Relative Position"] --> net1["Linear + SiLU"]
        net1 --> netN["N-1 Linear + SiLU Layers"]
        netN --> output["Linear to Heads"]
    end

    subgraph "Usage in Transformer"
        Positions["Sequence Positions"] --> RelDist["Calculate Relative Distances"]
        RelDist --> Bias["Lookup Positional Bias"]
        Bias --> ModifyAttention["Add to Attention Scores"]
    end
```

The `RelativePositionBias` class:

- Takes relative positions as input
- Processes them through a small MLP network
- Outputs a bias for each attention head
- Is added to attention scores before softmax

Sources: [audiolm_pytorch/audiolm_pytorch.py:202-242]()

## Hierarchical Attention Mechanisms

AudioLM uses a hierarchical approach with three transformer models, each employing specialized attention mechanisms.

```mermaid
flowchart TD
    subgraph "Semantic Transformer"
        Sem["Semantic Tokens"] --> SelfAttn1["Self-Attention\n(Causal)"]
        Text1["Optional Text\nEmbeddings"] --> CrossAttn1["Cross-Attention"]
        SelfAttn1 --> CrossAttn1
    end
    
    subgraph "Coarse Transformer"
        SemEmbeds["Semantic Embeddings"] --> SelfAttn2["Self-Attention\n(Causal + Cross-sequence)"]
        CoarseEmbeds["Coarse Embeddings"] --> SelfAttn2
        Text2["Optional Text\nEmbeddings"] --> CrossAttn2["Cross-Attention"]
        SelfAttn2 --> CrossAttn2
    end
    
    subgraph "Fine Transformer"
        CoarseEmbedsF["Coarse Embeddings"] --> SelfAttn3["Self-Attention\n(Causal + Specialized Bias)"]
        FineEmbeds["Fine Embeddings"] --> SelfAttn3
        Text3["Optional Text\nEmbeddings"] --> CrossAttn3["Cross-Attention"]
        SelfAttn3 --> CrossAttn3
    end
    
    Sem --> SemEmbeds
    CoarseEmbeds --> CoarseEmbedsF
```

Features specific to each transformer:

1. **Semantic Transformer**:
   - Simple causal self-attention with optional text conditioning

2. **Coarse Transformer**:
   - Self-attention that works across both semantic and coarse sequence domains
   - Custom attention bias for cross-sequence interactions
   - Modified relative positional bias for inter-sequence attention

3. **Fine Transformer**:
   - Complex attention bias engineering for better coarse-to-fine alignment
   - Position-aware attention that considers both time steps and quantizer indices

Sources: [audiolm_pytorch/audiolm_pytorch.py:564-1368]()

## Advanced Attention Patterns in Fine Transformer

The Fine Transformer uses a particularly sophisticated attention mechanism to enable better interactions between coarse and fine acoustic tokens.

```mermaid
flowchart TD
    subgraph "Fine Transformer Attention Bias Calculation"
        Positions["Sequence Positions"] -->|"Track time steps"| RelPos["Relative Positions"]
        Quantizers["Quantizer Indices"] -->|"Track quantizer positions"| RelOffset["Relative Offsets"]
        
        RelPos --> MLP["Position-Offset MLP"]
        RelOffset --> MLP
        
        MLP --> BiasMatrix["Attention Bias Matrix"]
        BiasMatrix --> AddToAttention["Add to Attention Scores"]
    end
    
    subgraph "Custom Handling"
        StartToken["Start Token Position"] --> CustomBias["Specialized Null Bias"]
        CustomBias --> BiasMatrix
    end
```

Key aspects of this specialized attention:

1. **Dual Coordinates**: Tracks both sequence position (time) and quantizer position
2. **Parameterized Bias**: Uses an MLP to compute attention bias from relative positions
3. **Memory Efficient**: Computes biases for a small set of possible relative positions rather than all pairwise combinations
4. **Special Handling**: Custom bias for start tokens and cross-quantizer interactions

Sources: [audiolm_pytorch/audiolm_pytorch.py:1062-1298]()

## Attention Configurations and Options

The attention mechanisms in AudioLM-PyTorch are highly configurable. Here's a summary of key configuration parameters:

| Parameter | Description | Default | Applicable Class |
|-----------|-------------|---------|------------------|
| `dim_head` | Dimension of each attention head | `64` | `Attention` |
| `heads` | Number of attention heads | `8` | `Attention` |
| `causal` | Whether to use causal attention | `False` | `Attention`, `Attend` |
| `flash` | Whether to use flash attention | `False` | `Attend` |
| `dropout` | Attention dropout rate | `0.1` | `Attention`, `Attend` |
| `num_null_kv` | Number of null key/value pairs | `0` | `Attention` |
| `norm_context` | Whether to normalize context | `False` | `Attention` |
| `rel_pos_bias` | Whether to use relative positional bias | `True` | `Transformer` |
| `cond_as_self_attn_prefix` | Use conditioning as prefix | `False` | `Transformer` |

Sources: [audiolm_pytorch/audiolm_pytorch.py:265-276](), [audiolm_pytorch/attend.py:36-41](), [audiolm_pytorch/audiolm_pytorch.py:411-427]()

## Flash Attention Implementation

Flash Attention is an optimization that significantly speeds up attention computation. AudioLM-PyTorch implements automatic detection and configuration of Flash Attention based on hardware capabilities.

```mermaid
flowchart TD
    Init["Attend Initialization"] --> Detect{"Detect Hardware"}
    
    Detect -->|"A100 GPU"| ConfigA100["Configure for\nFlash Attention"]
    Detect -->|"Other GPU"| ConfigOther["Configure for\nMath/Memory\nEfficient Attention"]
    Detect -->|"CPU or\nPyTorch < 2.0"| ConfigCPU["Use Standard\nAttention"]
    
    Forward["Forward Pass"] --> IsFlash{"Flash Enabled?"}
    IsFlash -->|"Yes"| UseFlash["Use F.scaled_dot_product_attention\nwith Hardware Config"]
    IsFlash -->|"No"| UseStandard["Use Standard\nEinsum Implementation"]
```

The Flash Attention implementation:

1. Detects whether PyTorch 2.0+ is available
2. Identifies GPU type (A100 vs others)
3. Creates appropriate configuration for each hardware type
4. During forward pass, automatically uses the optimized implementation when possible
5. Falls back to standard implementation when needed

Sources: [audiolm_pytorch/attend.py:42-68](), [audiolm_pytorch/attend.py:69-96]()

## Attention Flow in Transformer Layers

The following diagram shows how attention flows through a single transformer layer in AudioLM-PyTorch:

```mermaid
flowchart TD
    Input["Input Tokens"] --> GradShrink["Gradient Shrink"]
    
    GradShrink --> SelfAttn["Self-Attention"]
    RelPosBias["Relative Positional Bias"] --> SelfAttn
    SelfAttnMask["Self-Attention Mask"] --> SelfAttn
    KVCache["KV Cache (optional)"] --> SelfAttn
    
    SelfAttn --> ValueResidual["Value Residual\n(optional)"]
    ValueResidual --> HasCross{"Has Cross\nAttention?"}
    
    HasCross -->|"Yes"| CrossAttn["Cross-Attention"]
    Context["Context (text/audio)"] --> CrossAttn
    ContextMask["Context Mask"] --> CrossAttn
    CrossAttn --> CrossValueRes["Cross Value Residual\n(optional)"]
    
    HasCross -->|"No"| FF["Feed Forward"]
    CrossValueRes --> FF
    
    FF --> Out["Layer Output"]
```

Key attention flow features:

1. **Gradient Shrinking**: Applied to inputs to improve stability
2. **KV Caching**: Optional caching of key/value pairs for efficient generation
3. **Value Residual**: Remembers attention values across layers for better learning
4. **Multiple Residual Streams**: Can maintain multiple parallel residual streams
5. **Hyper Connections**: Optimized residual connection management

Sources: [audiolm_pytorch/audiolm_pytorch.py:461-560]()

## Integration with AudioLM Architecture

Attention mechanisms are core to all three transformers in the AudioLM hierarchy. Here's how they integrate with the broader architecture:

```mermaid
flowchart TD
    subgraph "AudioLM System"
        Audio["Raw Audio"] --> Features["Feature Extraction\n(wav2vec/hubert)"]
        Audio --> Codec["Audio Codec\n(SoundStream/Encodec)"]
        
        Features --> SemTokens["Semantic Tokens"]
        SemTokens --> SemTransformer["SemanticTransformer\n(with Attention)"]
        
        SemTransformer --> GenSemTokens["Generated Semantic Tokens"]
        GenSemTokens --> CoarseTransformer["CoarseTransformer\n(with Attention)"]
        
        Codec --> AudioTokens["Coarse & Fine Audio Tokens"]
        AudioTokens --> CoarseTransformer
        
        CoarseTransformer --> CoarseTokens["Generated Coarse Tokens"]
        CoarseTokens --> FineTransformer["FineTransformer\n(with Specialized Attention)"]
        
        FineTransformer --> FineTokens["Generated Fine Tokens"]
        FineTokens --> Codec
        Codec --> GeneratedAudio["Generated Audio"]
    end
    
    Text["Optional Text Input"] --> TextEncoder["Text Encoder"]
    TextEncoder -->|"Conditions"| SemTransformer
    TextEncoder -->|"Conditions"| CoarseTransformer
    TextEncoder -->|"Conditions"| FineTransformer
```

The attention mechanisms play different roles in each transformer:

1. **Semantic Transformer**: Uses attention to model semantic content and high-level structure
2. **Coarse Transformer**: Uses attention to convert semantic tokens to coarse acoustic tokens
3. **Fine Transformer**: Uses specialized attention to refine coarse tokens into detailed fine tokens

Sources: [audiolm_pytorch/audiolm_pytorch.py:2141-2254]()

## Performance Optimizations

AudioLM-PyTorch implements several optimizations for attention to improve training and inference efficiency:

1. **Flash Attention**: Uses the most efficient attention implementation based on hardware
2. **KV Caching**: Caches computed key/value pairs during autoregressive generation
3. **Gradient Shrinking**: Reduces attention network instability
4. **Value Residual Learning**: Reuses values across layers for better convergence
5. **Structured Dropout**: Intelligent dropout patterns for better regularization
6. **Hyper Connections**: Optimized residual stream architecture

Sources: [audiolm_pytorch/audiolm_pytorch.py:438-447](), [audiolm_pytorch/attend.py:69-96](), [audiolm_pytorch/audiolm_pytorch.py:476-478]()

## Handling Conditional Generation

Attention mechanisms in AudioLM-PyTorch support classifier-free guidance for conditional generation:

```mermaid
flowchart TD
    Input["Input Tokens"] --> CondBranch["Forward with\nConditioning"]
    Input --> UncondBranch["Forward with\nDropped Conditioning"]
    
    CondBranch --> CondLogits["Conditional Logits"]
    UncondBranch --> UncondLogits["Unconditional Logits"]
    
    CondLogits --> ScaledLogits["Scaled Logits =\nUncond + (Cond - Uncond) × scale"]
    UncondLogits --> ScaledLogits
    
    ScaledLogits --> Sample["Sample from\nScaled Logits"]
```

This mechanism, implemented in the `forward_with_cond_scale` methods:

1. Computes logits with and without conditioning
2. Scales the difference based on the conditioning strength parameter
3. Enables controlled tradeoff between coherence and adherence to the conditioning signal

Sources: [audiolm_pytorch/audiolm_pytorch.py:640-668](), [audiolm_pytorch/audiolm_pytorch.py:818-855](), [audiolm_pytorch/audiolm_pytorch.py:1097-1133]()