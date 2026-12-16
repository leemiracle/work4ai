<!-- source: DeepWiki mcp.deepwiki.com · repo usefulsensors/moonshine · page 2 Core Architecture · fetched 2026-11-25 -->

# Core Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [model-card.md](model-card.md)
- [moonshine/__init__.py](moonshine/__init__.py)
- [moonshine/assets/beckett.wav](moonshine/assets/beckett.wav)
- [moonshine/model.py](moonshine/model.py)

</details>



## Purpose and Scope

This document outlines the core architecture of the Moonshine speech-to-text system, focusing on the fundamental components and interactions that enable audio transcription. It covers the structural design of the model pipeline, from audio input to text output, detailing the encoder-decoder architecture, key classes, and data flow patterns.

For installation instructions, see [Installation Guide](#1.1). For ONNX-specific implementation details, see [ONNX Implementation](#3). For usage examples and API documentation, see [API Reference](#4).

## System Overview

Moonshine is a lightweight speech recognition system designed around an encoder-decoder architecture. The system transforms raw audio into text through a three-stage pipeline: audio preprocessing, encoding, and decoding.

```mermaid
flowchart LR
    A["Audio Input"] --> P["AudioPreprocessor"]
    P --> E["Encoder"]
    E --> AF["Audio Features"]
    AF --> D["Decoder"]
    D --> T["Text Tokens"]
    T --> TO["Text Output"]
    
    subgraph "Core Moonshine Pipeline"
        P
        E
        AF
        D
    end
```

Sources: [moonshine/model.py:5-633]()

## Component Architecture

The Moonshine model consists of three primary components that work together to process audio and generate transcriptions:

```mermaid
classDiagram
    class Moonshine {
        preprocessor: AudioPreprocessor
        encoder: Encoder
        decoder: Decoder
        generate(audio, max_len)
    }
    
    class AudioPreprocessor {
        preprocess: Model
        __call__(inputs)
    }
    
    class Encoder {
        encoder: Model
        __call__(x, seq_len)
    }
    
    class Decoder {
        embedding_layer: ReversibleEmbedding
        decoder_layers: [DecoderLayer]
        post_norm: LayerNormalization
        uncached_call(inputs, context, seq_len)
        cached_call(inputs, context, seq_len, cache)
    }
    
    Moonshine --> AudioPreprocessor
    Moonshine --> Encoder
    Moonshine --> Decoder
```

Sources: [moonshine/model.py:578-633]()

### Moonshine Class

The `Moonshine` class serves as the main entry point for model operations. It integrates the three core components and provides the primary interface for generating transcriptions from audio.

Key attributes:
- `preprocessor`: Handles audio preprocessing
- `encoder`: Encodes preprocessed audio into features
- `decoder`: Converts audio features to text tokens

Key method:
- `generate(audio, max_len)`: Processes audio through the entire pipeline and returns tokens

Sources: [moonshine/model.py:578-633]()

## Audio Preprocessing

The `AudioPreprocessor` transforms raw audio waveforms into features suitable for the encoder. It applies a series of convolutional layers to extract meaningful representations from the audio signal.

```mermaid
flowchart LR
    A["Audio Input [None, 1]"] --> C1["Conv1D
    (dim, kernel=127, stride=64)"]
    C1 --> T1["Tanh"]
    T1 --> GN["GroupNormalization"]
    GN --> C2["Conv1D
    (2*dim, kernel=7, stride=3)"]
    C2 --> G1["GELU"]
    G1 --> C3["Conv1D
    (dim, kernel=3, stride=2)"]
    C3 --> G2["GELU"]
    G2 --> O["Output [None, dim]"]
```

Sources: [moonshine/model.py:6-32]()

The audio preprocessing architecture applies downsampling and feature extraction through:
1. Initial 1D convolution with a large kernel (127) and stride (64)
2. Tanh activation and group normalization
3. Two additional convolutional layers with GELU activations
4. Progressive reduction in temporal dimension while increasing feature dimension

## Encoder Architecture

The encoder transforms preprocessed audio features into a contextual representation that captures the semantic content of the speech.

```mermaid
flowchart TB
    subgraph "Encoder"
        Input["Preprocessed Audio"] --> Layers["Encoder Layers (x n_layers)"]
        Layers --> FN["Final LayerNorm"]
        FN --> Output["Encoded Features"]
        
        subgraph "Encoder Layer"
            In["Input"] --> N1["LayerNorm"]
            N1 --> A["Multi-Head Attention with RoPE"]
            A --> Add1["Add (Residual)"]
            Add1 --> N2["LayerNorm"]
            N2 --> FF["Feed-Forward Network"]
            FF --> Add2["Add (Residual)"]
            Add2 --> Out["Output"]
        end
    end
```

Sources: [moonshine/model.py:205-237]()

Key components of the encoder:
- **Rotary Position Embedding (RoPE)**: Provides positional information to the self-attention mechanism
- **Multiple encoder layers**: Each containing self-attention and feed-forward blocks
- **Residual connections**: Help maintain gradient flow during training
- **Layer normalization**: Stabilizes the learning process

## Decoder Architecture

The decoder converts the encoded audio features into text tokens using a sequence-to-sequence approach. It employs a cross-attention mechanism to attend to the encoded audio features.

```mermaid
flowchart TB
    subgraph "Decoder"
        Input["Token Input"] --> Embed["Token Embedding"]
        Embed --> Layers["Decoder Layers (x n_layers)"]
        EncFeatures["Encoder Features"] --> Layers
        Layers --> PostNorm["Final LayerNorm"]
        PostNorm --> Rev["Reversible Embedding"]
        Rev --> Logits["Token Logits"]
        
        subgraph "Decoder Layer"
            In["Input"] --> N1["LayerNorm 1"]
            N1 --> A1["Causal Self-Attention with RoPE"]
            A1 --> Add1["Add (Residual)"]
            Add1 --> N2["LayerNorm 2"]
            N2 --> A2["Cross-Attention with Encoder"]
            EncFeat["Encoder Features"] --> A2
            A2 --> Add2["Add (Residual)"]
            Add2 --> N3["LayerNorm 3"]
            N3 --> FF["Feed-Forward Network"]
            FF --> Add3["Add (Residual)"]
            Add3 --> Out["Output"]
        end
    end
```

Sources: [moonshine/model.py:348-577]()

Key components of the decoder:
- **Embedding layer**: Converts token indices to vectors
- **Causal self-attention**: Ensures autoregressive behavior (tokens can only attend to previous tokens)
- **Cross-attention**: Allows the decoder to attend to relevant parts of the audio encoding
- **Cache mechanism**: Enables efficient inference by caching keys and values from previous steps
- **Reversible embedding**: Uses the same weight matrix for both embedding and output projection (weight tying)

## Inference Process

The inference process demonstrates how all components work together to generate text from audio:

```mermaid
sequenceDiagram
    participant Audio as Audio Input
    participant Preprocessor as AudioPreprocessor
    participant Encoder as Encoder
    participant Decoder as Decoder
    participant Output as Text Output
    
    Audio->>Preprocessor: Raw audio
    Preprocessor->>Encoder: Preprocessed features
    Encoder->>Decoder: Encoded audio features
    Note over Decoder: Initialize with <BOS> token
    
    loop Until <EOS> or max_len
        Decoder->>Decoder: Generate next token
        Decoder->>Decoder: Update cache
    end
    
    Decoder->>Output: Token sequence
```

Sources: [moonshine/model.py:610-633]()

The inference workflow:
1. Raw audio is processed through the `AudioPreprocessor`
2. Preprocessed audio is encoded by the `Encoder`
3. The `Decoder` starts with a beginning-of-sequence (BOS) token
4. The decoder generates tokens autoregressively, using previously generated tokens and encoder output
5. Generation continues until an end-of-sequence (EOS) token is predicted or max length is reached

## Model Variants

Moonshine comes in two primary model variants with different parameter sizes and capabilities:

| Model | Parameters | Dimensions | Encoder Layers | Decoder Layers |
|-------|------------|------------|----------------|----------------|
| tiny  | 27M        | 288        | 6              | 6              |
| base  | 61M        | 416        | 8              | 8              |

Sources: [moonshine/model.py:647-656](), [model-card.md:9-14]()

## Attention Mechanisms

Moonshine implements several specialized attention mechanisms:

```mermaid
classDiagram
    class MHAWithRope {
        call(query, value, key, rot_pos_emb)
    }
    
    class MHACausalWithRope {
        call(query, value, key, rot_pos_emb, value_cache, key_cache)
        _compute_causal_mask()
    }
    
    class MHAPrecomputedKV {
        call(query, value, key, key_cache, value_cache)
    }
    
    class RotaryEmbedding {
        inv_freq
        call(t)
    }
    
    MHAWithRope --> RotaryEmbedding : uses
    MHACausalWithRope --> RotaryEmbedding : uses
```

Sources: [moonshine/model.py:59-345]()

Key attention components:
- **MHAWithRope**: Multi-head attention with Rotary Position Embedding (RoPE) for the encoder
- **MHACausalWithRope**: Causal multi-head attention with RoPE for the decoder's self-attention
- **MHAPrecomputedKV**: Cross-attention mechanism for the decoder to attend to encoder outputs
- **RotaryEmbedding**: Implementation of RoPE that encodes relative positions directly in the attention space

## Feed-Forward Networks

Moonshine utilizes two types of feed-forward networks:

```mermaid
flowchart LR
    subgraph "FFLinearGelu"
        IL["Input"] --> D1["Dense (dim*ff_mult)"]
        D1 --> G["GELU"]
        G --> D2["Dense (dim)"]
        D2 --> OL["Output"]
    end
    
    subgraph "FFSwiGLU"
        IS["Input"] --> DS["Dense (dim*ff_mult*2)"]
        DS --> Split["Split"]
        Split --> V["Value Path"]
        Split --> Ga["Gate Path"]
        Ga --> Si["SiLU"]
        V --> Mult["Multiply"]
        Si --> Mult
        Mult --> DO["Dense (dim)"]
        DO --> OS["Output"]
    end
```

Sources: [moonshine/model.py:82-121]()

The two feed-forward network implementations:
- **FFLinearGelu**: Traditional feed-forward network with GELU activation
- **FFSwiGLU**: SwiGLU variant with gating mechanism for improved performance

## Model Initialization and Loading

```mermaid
flowchart TD
    Start["load_model()"] --> Check["Check model_name"]
    Check --> |"moonshine/base"| Create1["Create Moonshine(416, 416, 8, 8, 8)"]
    Check --> |"moonshine/tiny"| Create2["Create Moonshine(288, 288, 8, 6, 6)"]
    Create1 --> GetWeights1["Download weights from HuggingFace"]
    Create2 --> GetWeights2["Download weights from HuggingFace"]
    GetWeights1 --> Load1["model._load_weights()"]
    GetWeights2 --> Load2["model._load_weights()"]
    Load1 --> Return1["Return model"]
    Load2 --> Return2["Return model"]
```

Sources: [moonshine/model.py:636-656]()

The model loading process:
1. The `load_model` function takes a model name parameter
2. Based on the model name, it creates a `Moonshine` instance with appropriate parameters
3. Model weights are downloaded from HuggingFace Hub
4. Weights are loaded into the preprocessor, encoder, and decoder components
5. The configured model is returned, ready for inference

## Data Flow

The complete data flow through the Moonshine system during inference:

```mermaid
flowchart LR
    Audio["Audio Input
    [batch, samples, 1]"] --> Preproc["AudioPreprocessor"]
    Preproc --> EncInput["Preprocessed Audio
    [batch, seq_len, dim]"]
    EncInput --> Encoder["Encoder"]
    Encoder --> EncOutput["Audio Features
    [batch, enc_seq_len, dim]"]
    Token["Initial Token [1]"] --> Dec1["Decoder (Uncached)"]
    EncOutput --> Dec1
    Dec1 --> Token1["Token 1"]
    Token1 --> Dec2["Decoder (Cached)"]
    EncOutput --> Dec2
    Dec1 --> |"Cache"| Dec2
    Dec2 --> Token2["Token 2"]
    Token2 --> DecN["Decoder (Cached)..."]
    EncOutput --> DecN
    Dec2 --> |"Cache"| DecN
    DecN --> TokenN["Token N"]
    TokenN --> |"Until EOS (2) or max_len"| Tokens["Final Token Sequence"]
```

Sources: [moonshine/model.py:610-633]()

The key flow steps during inference:
1. Audio is preprocessed by downsampling and feature extraction
2. The encoder processes the audio features into a context-rich representation
3. The decoder begins with a start token and generates the first output token
4. Subsequent tokens are generated using cached computations from previous steps
5. Generation continues until an end token is produced or maximum length is reached

---

