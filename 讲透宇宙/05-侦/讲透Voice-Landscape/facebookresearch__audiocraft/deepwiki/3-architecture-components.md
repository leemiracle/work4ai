<!-- source: DeepWiki mcp.deepwiki.com · repo facebookresearch/audiocraft · page 3 Architecture Components · fetched 2026-12-09 -->

# Architecture Components

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [audiocraft/models/audiogen.py](audiocraft/models/audiogen.py)
- [audiocraft/models/encodec.py](audiocraft/models/encodec.py)
- [audiocraft/models/lm.py](audiocraft/models/lm.py)
- [audiocraft/modules/codebooks_patterns.py](audiocraft/modules/codebooks_patterns.py)
- [docs/MUSICGEN.md](docs/MUSICGEN.md)
- [tests/models/test_musicgen.py](tests/models/test_musicgen.py)

</details>



This page provides an overview of the key architectural components shared across AudioCraft models. These reusable components form the foundation for audio generation models like MusicGen, AudioGen, MAGNeT, and JASCO.

For information about specific models that build upon these components, see [Core Models](#2).

## Overview

AudioCraft is built around several core architectural components that work together to enable high-quality audio generation:

```mermaid
flowchart TD
    subgraph "AudioCraft Architecture Components"
        A["Compression Model (EnCodec)"] <--> |"Audio ↔ Tokens"| B["Discrete Token Space"]
        B <--> |"Token Generation"| C["Language Model"]
        D["Codebook Pattern Provider"] --> |"Defines token interleaving"| C
        E["Conditioning System"] --> |"Provides context"| C
    end
```

The framework uses a two-stage approach to audio generation:
1. **Compression Model**: Converts between raw audio and discrete tokens
2. **Language Model**: Generates sequences of tokens based on conditioning information
3. **Codebook Pattern Provider**: Defines how multiple streams of tokens interact
4. **Conditioning System**: Processes inputs like text to guide generation

This modular architecture enables efficient development of different audio generation models while sharing core components.

Sources: 
- AudioCraft Model Architecture diagrams

## Compression Models

The compression model component serves as an audio tokenizer, converting between continuous audio waveforms and discrete tokens that language models can operate on.

```mermaid
classDiagram
    class CompressionModel {
        <<abstract>>
        +encode(audio) Tokens, Scale
        +decode(tokens, scale) Audio
        +frame_rate float
        +sample_rate int
        +cardinality int
        +num_codebooks int
    }
    
    CompressionModel <|-- EncodecModel
    CompressionModel <|-- DAC
    CompressionModel <|-- HFEncodecCompressionModel
    
    class EncodecModel {
        +encoder Module
        +decoder Module
        +quantizer BaseQuantizer
        +forward() QuantizedResult
    }
```

The `CompressionModel` abstract class defines the interface for all audio compression models. The main implementation is `EncodecModel`, which consists of:

- An **encoder** that converts audio to continuous embeddings
- A **quantizer** that discretizes these embeddings into tokens
- A **decoder** that reconstructs audio from these tokens

Key characteristics:
- **Multiple codebooks**: Typically uses 4-8 parallel streams of tokens
- **Fixed frame rate**: Usually operates at 50Hz (one token per 20ms of audio)
- **High cardinality**: Each token can take one of 1024 or 2048 possible values

Sources:
- [audiocraft/models/encodec.py:28-85]()
- [audiocraft/models/encodec.py:125-260]()

## Language Models

The language model generates sequences of discrete tokens that will be decoded into audio. It's implemented as a transformer-based auto-regressive model that can operate on multiple streams of tokens simultaneously.

```mermaid
classDiagram
    class LMModel {
        +pattern_provider CodebooksPatternProvider
        +condition_provider ConditioningProvider
        +fuser ConditionFuser
        +transformer StreamingTransformer
        +emb[] ModuleList
        +linears[] ModuleList
        +compute_predictions() LMOutput
        +generate() Tensor
    }
    
    class StreamingTransformer {
        +layers[] ModuleList
        +streaming_state State
        +forward() Tensor
    }
    
    LMModel --> StreamingTransformer
```

The core implementation is `LMModel`, which includes:
- **Token embeddings**: One embedding layer per codebook
- **Transformer**: Processes token sequences with self-attention
- **Output projections**: Convert transformer outputs to token logits
- **Pattern provider**: Defines how multiple codebooks interact
- **Condition fuser**: Integrates conditioning signals

The language model includes several key capabilities:
- **Multiple sampling strategies**: Greedy, temperature, top-k, top-p
- **Classifier-free guidance**: Balances conditioned vs. unconditioned generation
- **Streaming support**: Efficient processing of long sequences
- **Multi-codebook generation**: Coordinated prediction across codebooks

Sources:
- [audiocraft/models/lm.py:120-587]()

## Codebook Patterns

The pattern providers define different strategies for interleaving multiple codebook streams. These patterns determine how the language model processes and generates tokens.

```mermaid
classDiagram
    class CodebooksPatternProvider {
        <<abstract>>
        +n_q int
        +get_pattern(timesteps) Pattern
    }
    
    CodebooksPatternProvider <|-- DelayedPatternProvider
    DelayedPatternProvider <|-- ParallelPatternProvider
    CodebooksPatternProvider <|-- UnrolledPatternProvider
    CodebooksPatternProvider <|-- CoarseFirstPattern
    CodebooksPatternProvider <|-- MusicLMPattern
    
    class Pattern {
        +layout PatternLayout
        +timesteps int
        +n_q int
        +build_pattern_sequence()
        +revert_pattern_sequence()
    }
    
    CodebooksPatternProvider --> Pattern
```

The most widely used pattern is the `DelayedPatternProvider`, which introduces delays between codebooks. This creates dependencies between codebooks while reducing the total number of autoregressive steps needed.

### Delayed Pattern Example

```mermaid
flowchart LR
    subgraph "Original Tokens"
        A1["Codebook 1: [1,2,3,4]"]
        A2["Codebook 2: [1,2,3,4]"]
        A3["Codebook 3: [1,2,3,4]"]
        A4["Codebook 4: [1,2,3,4]"]
    end
    
    subgraph "Pattern (delays=[0,1,2,3])"
        B1["Step 1: [C1_1, S, S, S]"]
        B2["Step 2: [C1_2, C2_1, S, S]"]
        B3["Step 3: [C1_3, C2_2, C3_1, S]"]
        B4["Step 4: [C1_4, C2_3, C3_2, C4_1]"]
        B5["Step 5: [S, C2_4, C3_3, C4_2]"]
        B6["Step 6: [S, S, C3_4, C4_3]"]
        B7["Step 7: [S, S, S, C4_4]"]
    end
    
    A1 & A2 & A3 & A4 --> B1 & B2 & B3 & B4 & B5 & B6 & B7
```

In this pattern, S represents a special token, and each codebook is delayed relative to the previous one. This allows the model to generate tokens with appropriate dependencies between codebooks.

Sources:
- [audiocraft/modules/codebooks_patterns.py:272-303]()
- [audiocraft/modules/codebooks_patterns.py:305-357]()

## Token Generation Process

The token generation process combines all these components to produce audio:

```mermaid
flowchart TD
    A["Input (Text/Audio)"] --> B["Conditioning System"]
    C["Audio Prompt (optional)"] --> D["EnCodec Encoder"]
    D --> E["Prompt Tokens"]
    
    B --> F["Conditioning Tensors"]
    E --> G["Language Model"]
    F --> G
    
    G -->|"Autoregressive Generation"| H["Generated Tokens"]
    H --> I["EnCodec Decoder"]
    I --> J["Generated Audio"]
```

The generation process follows these steps:
1. Process conditioning inputs (text descriptions, melody, etc.)
2. Tokenize audio prompts (if provided) using EnCodec
3. Generate tokens using the language model, guided by conditioning
4. Decode the generated tokens back to audio using EnCodec

The `LMModel.generate()` method ([audiocraft/models/lm.py:420-587]()) implements this process, supporting various generation parameters:
- `use_sampling`: Whether to use sampling or greedy generation
- `temp`: Sampling temperature
- `top_k`/`top_p`: Sampling restrictions
- `cfg_coef`: Classifier-free guidance strength
- `max_gen_len`: Maximum generation length

Sources:
- [audiocraft/models/lm.py:269-321]()
- [audiocraft/models/lm.py:420-587]()
- [tests/models/test_musicgen.py:13-65]()

## Component Integration

These architectural components are integrated in the generation models through a common base class:

```mermaid
classDiagram
    class BaseGenModel {
        +compression_model CompressionModel
        +lm LMModel
        +set_generation_params()
        +generate()
        +generate_continuation()
    }
    
    BaseGenModel <|-- MusicGen
    BaseGenModel <|-- AudioGen
    BaseGenModel <|-- MAGNeT
    BaseGenModel <|-- JASCO
    
    class EncodecModel {
    }
    
    class LMModel {
    }
    
    BaseGenModel --> EncodecModel : compression_model
    BaseGenModel --> LMModel : lm
```

The integration provides a unified API for:
- Text-to-audio generation
- Audio continuation
- Unconditional generation
- Various conditioning types (text, melody, style, etc.)

This shared architecture allows for rapid development of new audio generation models while maintaining consistent interfaces.

Sources:
- [audiocraft/models/audiogen.py:23-93]()

## Summary

AudioCraft's architecture components provide a modular, efficient approach to audio generation:

| Component | Purpose | Key Implementations |
|-----------|---------|---------------------|
| Compression Model | Audio ↔ Tokens conversion | EncodecModel, DAC |
| Language Model | Token sequence generation | LMModel, StreamingTransformer |
| Pattern Provider | Token stream interleaving | DelayedPatternProvider |
| Conditioning System | Process guiding inputs | ConditioningProvider, ConditionFuser |

These components work together to enable various audio generation tasks across different models in the AudioCraft ecosystem.

For more detailed information about specific components:
- [EnCodec and Compression Models](#3.1)
- [Language Models](#3.2)
- [Streaming Transformer Architecture](#3.3)
- [Conditioning Systems](#4)

---

