<!-- source: DeepWiki mcp.deepwiki.com · repo lucidrains/audiolm-pytorch · page 2 Architecture · fetched 2026-12-09 -->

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

