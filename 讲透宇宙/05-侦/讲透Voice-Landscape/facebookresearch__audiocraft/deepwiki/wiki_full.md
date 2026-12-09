# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [README.md](README.md)
- [audiocraft/__init__.py](audiocraft/__init__.py)
- [audiocraft/optim/fsdp.py](audiocraft/optim/fsdp.py)
- [docs/WATERMARKING.md](docs/WATERMARKING.md)
- [requirements.txt](requirements.txt)

</details>



AudioCraft is a PyTorch library for deep learning research on audio generation. It provides a comprehensive framework for developing and deploying state-of-the-art AI generative models that produce high-quality audio, including music, sound effects, and other audio content.

## Purpose and Scope

AudioCraft serves as a unified platform for audio generation research, with particular emphasis on text-to-audio and conditioning-to-audio tasks. The framework includes:

1. Implementation of state-of-the-art audio generation models
2. Training infrastructure for model development
3. Inference code for using pretrained models
4. Utilities for audio processing and evaluation

The library supports various audio generation tasks, including music generation, general sound generation, audio compression/decompression, and audio watermarking.

Sources: [README.md:6-7](), [audiocraft/__init__.py:6-22]()

## Core Models

AudioCraft includes several flagship models:

- **MusicGen**: A controllable text-to-music generation model
- **AudioGen**: A text-to-sound model for general audio generation
- **EnCodec**: A high-fidelity neural audio codec that serves as a tokenizer for other models
- **MultiBand Diffusion**: A diffusion-based decoder compatible with EnCodec
- **MAGNeT**: A non-autoregressive model for text-to-music and text-to-sound generation
- **AudioSeal**: An audio watermarking system
- **MusicGen Style**: A text-and-style-to-music model
- **JASCO**: A text-to-music model conditioned on chords, melodies, and drum tracks

For detailed information about specific models, refer to their respective documentation pages:
- MusicGen [2.1]
- MusicGen-Style [2.2]
- MAGNeT [2.3]
- JASCO [2.4]
- MultiBand Diffusion [2.5]

### Core Models Hierarchy

```mermaid
graph TD
    A["BaseGenModel"] --> B["MusicGen"]
    A --> C["AudioGen"]
    A --> I["MAGNeT"]
    A --> J["JASCO"]
    
    subgraph "Architecture Components"
        D["EnCodecModel"] --> E["CompressionModel"]
        F["LMModel"] --> G["TransformerLM"]
        F --> H["MAGNeTLM"]
        K["MultiBandDiffusion"]
    end
    
    B --> D
    B --> F
    C --> D
    C --> F
    I --> D
    I --> H
    J --> D
    J --> F
    
    B -.-> K
    I -.-> K
```

Sources: [README.md:34-43]()

## Architecture Overview

AudioCraft is built around a modular architecture that enables flexible audio generation. The typical generation pipeline follows these steps:

1. **Input Processing**: Process input conditions (text, audio prompt, etc.)
2. **Tokenization**: Convert audio to discrete tokens using EnCodec
3. **Generation**: Generate new tokens using a language model
4. **Decoding**: Convert generated tokens back to audio

For more detailed information about architectural components, see [3].

### Audio Generation Pipeline

```mermaid
flowchart LR
    A["Text/Melody Inputs"] --> B["ConditioningProvider"]
    B --> C["LMModel"]
    D["Audio Prompt"] --> E["EnCodecModel.encode"]
    E --> F["Discrete Tokens"]
    F --> C
    
    C --> G["Generated Tokens"]
    G --> H["EnCodecModel.decode"]
    H --> I["Generated Audio"]
    
    G -.-> J["MultiBandDiffusion"]
    J -.-> I
    
    subgraph "Optional Quality Enhancement"
        J
    end
```

The architecture is modular, allowing different components to be swapped or combined. For example, MultiBand Diffusion can replace or enhance the standard EnCodec decoder to improve audio quality.

Sources: [README.md:34-43](), [audiocraft/__init__.py:10-22]()

## System Components

### Conditioning Systems

The conditioning system enables controlled generation based on various inputs. Different specialized conditioners process different types of inputs:

- **Text Conditioners**: Process text descriptions
- **Audio Conditioners**: Process audio inputs like melody or style
- **Joint Conditioners**: Process combined text-audio embeddings
- **Music-Specific Conditioners**: Process musical features like chords, melody, and drums (used in JASCO)

For more detailed information about conditioning systems, see [4].

### Conditioning System Architecture

```mermaid
graph TD
    A["ConditioningAttributes"] --> B["ConditioningProvider"]
    
    subgraph "Text Conditioners"
        C["T5Conditioner"]
        D["LUTConditioner"]
    end
    
    subgraph "Audio Conditioners"
        E["ChromaStemConditioner"]
        F["StyleConditioner"]
        G["FeatureExtractor"]
    end
    
    subgraph "Joint Conditioners"
        H["CLAPEmbeddingConditioner"]
    end
    
    subgraph "JASCO Conditioners"
        I["MelodyConditioner"]
        J["ChordsEmbConditioner"]
        K["DrumsConditioner"]
    end
    
    B --> C
    B --> D
    B --> E
    B --> F
    B --> G
    B --> H
    B --> I
    B --> J
    B --> K
    
    L["ConditionFuser"] --> M["Model Input"]
    
    B --> L
```

### Training Infrastructure

AudioCraft provides a comprehensive training infrastructure with model-specific solvers that inherit from a StandardSolver base class:

- **MusicGenSolver**: For training MusicGen models
- **MagnetSolver**: For training MAGNeT models
- **JascoSolver**: For training JASCO models
- **WatermarkSolver**: For training AudioSeal watermarking models

The training infrastructure uses Fully Sharded Data Parallel (FSDP) for efficient multi-GPU training, with the Dora framework handling configuration management.

For more detailed information about training infrastructure, see [5].

### Training Infrastructure Architecture

```mermaid
graph TD
    A["StandardSolver"] --> B["MusicGenSolver"]
    A --> C["MagnetSolver"]
    A --> D["JascoSolver"]
    A --> E["WatermarkSolver"]
    
    B --> F["Training Data"]
    C --> F
    D --> F
    E --> F
    
    B --> G["FSDP"]
    C --> G
    D --> G
    
    H["Configuration"] --> B
    H --> C
    H --> D
    H --> E
    
    I["Dora Framework"] --> H
```

Sources: [README.md:46-54](), [audiocraft/optim/fsdp.py:10-207](), [docs/WATERMARKING.md:1-41]()

### Demo Applications

AudioCraft includes several demo applications showcasing model capabilities:

- **musicgen_app.py**: Demo for MusicGen
- **musicgen_style_app.py**: Demo for MusicGen Style
- **jasco_demo.ipynb**: Demo for JASCO
- **magnet_demo.ipynb**: Demo for MAGNeT

For more information about demo applications, see [6].

## How Components Interact

The following diagram shows how the major components of AudioCraft interact during both inference and training:

### System Components Interaction

```mermaid
graph LR
    A["User"] --> B["Demo Applications"]
    B --> C["BaseGenModel instances"]
    
    C --> D["MusicGen.get_pretrained"]
    C --> E["AudioGen.get_pretrained"]
    C --> F["MAGNeT.get_pretrained"]
    C --> G["JASCO.get_pretrained"]
    
    H["ConditioningProvider"] --> D
    H --> E
    H --> F
    H --> G
    
    I["EnCodecModel"] --> D
    I --> E
    I --> F
    I --> G
    
    J["MultiBandDiffusion"] -.-> D
    J -.-> F
    
    K["StandardSolver"] --> L["Training Data"]
    L --> D
    L --> E
    L --> F
    L --> G
```

During inference, users interact with demo applications that load pretrained models. These models use EnCodec for audio processing and the conditioning system to process inputs. The generated output can optionally be enhanced using MultiBand Diffusion.

During training, the training infrastructure manages the process using model-specific solvers and appropriate datasets.

Sources: [README.md:34-43](), [audiocraft/__init__.py:6-22]()

## Dependencies and Requirements

AudioCraft requires Python 3.9, PyTorch 2.1.0, and various dependencies for audio processing and machine learning:

| Category | Key Dependencies |
|----------|-----------------|
| Audio Processing | av, julius, librosa, soundfile |
| Deep Learning | torch, torchaudio, xformers, transformers |
| Audio Codecs | encodec, demucs |
| UI | gradio |
| Metrics | torchmetrics, pesq, pystoi |

Additionally, it's recommended to have `ffmpeg` installed for audio file handling.

Sources: [requirements.txt:1-29](), [README.md:10-31]()

## Version History

AudioCraft has undergone several major updates, adding new models and capabilities:

| Version | Release Date | Key Additions |
|---------|-------------|---------------|
| 1.4.0a2 | 2025-01-14  | JASCO model (chords, drums, melody conditioning) |
| 1.4.0a1 | 2024-06-03  | AudioSeal watermarking, audio effects utilities |
| 1.3.0   | 2024-05-02  | MAGNeT model, FSDP improvements |
| 1.2.0   | 2024-01-11  | Stereo models, compression improvements |
| 1.1.0   | 2023-11-06  | Audio handling improvements, DAC support |
| 1.0.0   | 2023-09-07  | Training code for EnCodec, AudioGen, MusicGen |

Sources: [CHANGELOG.md:1-81](), [audiocraft/__init__.py:28]()

---

# Page: Core Models

# Core Models

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [README.md](README.md)
- [audiocraft/__init__.py](audiocraft/__init__.py)
- [audiocraft/models/audiogen.py](audiocraft/models/audiogen.py)
- [audiocraft/models/encodec.py](audiocraft/models/encodec.py)
- [audiocraft/modules/codebooks_patterns.py](audiocraft/modules/codebooks_patterns.py)
- [audiocraft/optim/fsdp.py](audiocraft/optim/fsdp.py)
- [docs/MUSICGEN.md](docs/MUSICGEN.md)
- [docs/WATERMARKING.md](docs/WATERMARKING.md)
- [tests/models/test_musicgen.py](tests/models/test_musicgen.py)

</details>



This page provides an overview of the primary audio generation models in the AudioCraft framework, their architecture, and relationships. These models serve as the foundation for various audio generation tasks, including text-to-music, text-to-sound, and controllable music generation. For information about the underlying architecture components that these models use, see [Architecture Components](#3).

## Base Generation Architecture

AudioCraft implements several audio generation models that share a common foundation. All generation models inherit from the `BaseGenModel` class and follow a two-stage architecture:

1. **Audio Tokenization**: Using a compression model (typically EnCodec) to convert audio between waveform and discrete token representations
2. **Token Generation**: Using a language model to generate sequences of discrete tokens, which are then decoded back to audio

```mermaid
graph TD
    A["BaseGenModel"] --> B["MusicGen"]
    A --> C["AudioGen"]
    A --> D["MAGNeT"]
    A --> E["JASCO"]
    
    subgraph "Core Components"
        F["CompressionModel<br>(EnCodec)"]
        G["LMModel"]
        H["ConditioningProvider"]
    end
    
    B --> F
    B --> G
    B --> H
    C --> F
    C --> G
    C --> H
    D --> F
    D --> G
    D --> H
    E --> F
    E --> G
    E --> H
```

Sources: [audiocraft/models/audiogen.py:23-67]()), [README.md:35-43]())

## Core Models Overview

AudioCraft provides several pretrained models for different audio generation tasks:

| Model | Purpose | Key Features |
|-------|---------|--------------|
| MusicGen | Text-to-music generation | Supports text prompts and optional melody conditioning |
| AudioGen | Text-to-sound generation | Specialized for general audio generation |
| MAGNeT | Non-autoregressive text-to-audio | Faster generation with parallel decoding |
| JASCO | Fine-grained controllable music generation | Supports conditioning on chords, melodies, and drum tracks |
| MusicGen-Style | Style-controlled text-to-music | Adds style conditioning beyond text descriptions |

Each model can be instantiated through its respective `get_pretrained()` method, which loads the appropriate compression and language models.

Sources: [README.md:35-43]()), [CHANGELOG.md:7-9]())

## Model Architecture and Data Flow

The following diagram illustrates the typical data flow during generation with AudioCraft models:

```mermaid
flowchart LR
    A["Input<br>(Text/Audio)"] --> B["ConditioningProvider"]
    B --> C["LMModel"]
    C --> D["Token Generation"]
    D --> E["CompressionModel<br>(Decoder)"]
    E --> F["Generated Audio"]
    
    subgraph "Optional Enhancement"
        G["MultiBand Diffusion"]
    end
    
    E -.-> G
    G -.-> F
```

Sources: [audiocraft/models/encodec.py:125-260]()), [audiocraft/__init__.py:10-22]())

## Common Base Class

All audio generation models inherit from `BaseGenModel`, which defines the core functionality and interfaces:

```mermaid
classDiagram
    class BaseGenModel {
        +CompressionModel compression_model
        +LMModel lm
        +float max_duration
        +dict generation_params
        +float extend_stride
        +set_generation_params()
        +generate(prompts)
        +generate_continuation(prompt, prompt_len, prompts)
        +generate_unconditional(num_samples)
    }
    
    BaseGenModel <|-- MusicGen
    BaseGenModel <|-- AudioGen
    BaseGenModel <|-- MAGNeT
    BaseGenModel <|-- JASCO
```

The `BaseGenModel` class provides the following key functionalities:
- Setting generation parameters (sampling strategy, temperature, etc.)
- Generating audio from text prompts
- Continuing audio from existing audio prompts
- Unconditional audio generation

Sources: [audiocraft/models/audiogen.py:23-93]()), [tests/models/test_musicgen.py:7-65]())

## MusicGen

MusicGen is a text-to-music generation model that accepts text descriptions and optionally melody inputs to generate music. It is an autoregressive model based on a single-stage Transformer architecture that generates audio tokens which are then decoded to waveforms.

Key features:
- Text-to-music generation
- Melody-guided generation
- Multiple model sizes (small, medium, large)
- Support for stereo generation

Available pretrained models:
- `facebook/musicgen-small` (300M parameters)
- `facebook/musicgen-medium` (1.5B parameters)
- `facebook/musicgen-melody` (1.5B parameters, text+melody conditioning)
- `facebook/musicgen-large` (3.3B parameters)
- Stereo versions of all above models

Sources: [docs/MUSICGEN.md:1-86]()), [README.md:37]())

## AudioGen

AudioGen is a text-to-sound generation model, specialized for generating general audio rather than music. It shares the same architecture as MusicGen but is trained on a different dataset focused on general sound effects and environmental sounds.

Key features:
- Text-to-sound generation
- Same underlying architecture as MusicGen

Available pretrained model:
- `facebook/audiogen-medium` (1.5B parameters)

Sources: [audiocraft/models/audiogen.py:1-93]()), [README.md:38]())

## MAGNeT

MAGNeT (non-Autoregressive Generation with Masked Encoding Tokens) is a non-autoregressive model for text-to-audio generation. Unlike MusicGen and AudioGen which generate tokens sequentially, MAGNeT can generate all tokens in parallel, making it significantly faster.

Key features:
- Non-autoregressive text-to-audio generation
- Parallel token generation for faster inference
- Support for both music and sound generation

Sources: [README.md:41]()), [CHANGELOG.md:20-22]())

## JASCO

JASCO (Joint Audio and Symbolic Conditioning) is a model for music generation with fine-grained controls. It extends the MusicGen architecture to support conditioning on symbolic music representations like chords, melodies, and drum patterns.

Key features:
- Text-to-music generation with fine-grained controls
- Support for chord conditioning
- Support for melody conditioning
- Support for drum pattern conditioning
- Joint conditioning on multiple musical elements

Sources: [README.md:43]()), [CHANGELOG.md:7-9]()), [audiocraft/__init__.py:20-22]())

## MusicGen-Style

MusicGen-Style extends the base MusicGen model with style conditioning, allowing for more controlled generation based on reference audio styles. This model can generate music that follows both text descriptions and the musical style of reference audio samples.

Key features:
- Text-and-style-to-music generation
- Style conditioning from reference audio
- Based on MusicGen architecture

Sources: [README.md:42]())

## MultiBand Diffusion

While not a core generation model itself, MultiBand Diffusion is an important enhancement component that can be used with the core models to improve generation quality. It replaces the standard EnCodec decoder with a diffusion-based decoder that can produce higher quality audio outputs.

```mermaid
flowchart LR
    A["Generated Tokens"] --> B["Standard Decoder<br>(EnCodec)"]
    A --> C["MultiBand<br>Diffusion Decoder"]
    
    B --> D["Standard Quality<br>Audio Output"]
    C --> E["Enhanced Quality<br>Audio Output"]
    
    subgraph "Quality Enhancement Path"
        C
        E
    end
    
    subgraph "Standard Path"
        B
        D
    end
```

MultiBand Diffusion is typically used with MusicGen and MAGNeT models to enhance the quality of their outputs.

Sources: [README.md:39-40]())

## Model Selection Guide

When choosing which model to use for a specific audio generation task:

| Task | Recommended Model | Notes |
|------|-------------------|-------|
| General music generation from text | MusicGen-medium | Best quality-to-performance ratio |
| High-quality music | MusicGen-large | Requires more GPU memory |
| Music with melody influence | MusicGen-melody | Accepts both text and melody inputs |
| Styled music generation | MusicGen-Style | For style transfer from reference audio |
| Sound effects/environments | AudioGen | Specialized for non-music audio |
| Fast generation | MAGNeT | Non-autoregressive for faster inference |
| Precise musical control | JASCO | For detailed control over musical elements |

For most use cases, MusicGen-medium (1.5B parameters) offers the best trade-off between generation quality and computational requirements.

Sources: [docs/MUSICGEN.md:63-66]())

## FSDP and Distributed Training

For training and running the larger models (medium and large), AudioCraft supports Fully Sharded Data Parallel (FSDP) for efficient multi-GPU training and inference. This allows the models to be trained and run on hardware with limited memory per GPU.

```mermaid
flowchart LR
    A["Model Parameters"] --> B["FSDP<br>Sharding"]
    B --> C["GPU 1<br>Parameter Shard"]
    B --> D["GPU 2<br>Parameter Shard"]
    B --> E["GPU N<br>Parameter Shard"]
    
    C --> F["Synchronized<br>Forward/Backward"]
    D --> F
    E --> F
    
    F --> G["Gradient<br>Reduction"]
    G --> H["Parameter<br>Update"]
    H --> A
```

The FSDP implementation in AudioCraft handles the complexities of model sharding, gradient synchronization, and parameter updates across multiple GPUs.

Sources: [audiocraft/optim/fsdp.py:8-206]())

## Codebook Patterns

A critical component of the audio generation pipeline is the handling of codebook patterns, which define how the discrete audio tokens are arranged and processed during training and generation. AudioCraft provides several patterns for different generation approaches:

```mermaid
classDiagram
    class CodebooksPatternProvider {
        +get_pattern(timesteps)
    }
    
    CodebooksPatternProvider <|-- DelayedPatternProvider
    CodebooksPatternProvider <|-- ParallelPatternProvider
    CodebooksPatternProvider <|-- UnrolledPatternProvider
    CodebooksPatternProvider <|-- CoarseFirstPattern
    CodebooksPatternProvider <|-- MusicLMPattern
    
    ParallelPatternProvider --|> DelayedPatternProvider
```

Different models may use different codebook patterns depending on their architecture and generation approach:
- MusicGen and AudioGen typically use `DelayedPatternProvider`
- MAGNeT may use `CoarseFirstPattern`
- JASCO can use specialized patterns for controlled generation

Sources: [audiocraft/modules/codebooks_patterns.py:1-549]())

---

# Page: MusicGen

# MusicGen

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [audiocraft/models/audiogen.py](audiocraft/models/audiogen.py)
- [audiocraft/models/encodec.py](audiocraft/models/encodec.py)
- [audiocraft/models/lm.py](audiocraft/models/lm.py)
- [audiocraft/models/musicgen.py](audiocraft/models/musicgen.py)
- [audiocraft/modules/codebooks_patterns.py](audiocraft/modules/codebooks_patterns.py)
- [docs/MUSICGEN.md](docs/MUSICGEN.md)
- [tests/models/test_musicgen.py](tests/models/test_musicgen.py)

</details>



MusicGen is a text-to-music generation model that allows users to create music from textual descriptions and optional melody inputs. This document covers the architecture, components, and usage of the MusicGen model in the AudioCraft framework. For information about MusicGen-Style, a variant of MusicGen that enables style-conditioned generation, see [MusicGen-Style](#2.2).

## Purpose and Overview

MusicGen is a single-stage autoregressive Transformer model designed for generating high-quality music from textual descriptions. Unlike some other music generation approaches, MusicGen uses a simple architecture that generates all codebooks in a single pass, with an optional delay between codebooks to enable parallel prediction. The model tokenizes audio using the EnCodec compression model and then generates new tokens through a language model, resulting in coherent and controllable music output.

Sources: [audiocraft/models/musicgen.py:8-10](), [docs/MUSICGEN.md:1-9]()

## Architecture Overview

```mermaid
flowchart TB
    subgraph "MusicGen Model"
        direction TB
        CM["CompressionModel (EnCodec)"]
        LM["LMModel (Transformer)"]
        MG["MusicGen Class"]
        
        CM -->|"encode/decode audio"| MG
        LM -->|"generate tokens"| MG
    end

    subgraph "Inputs"
        TXT["Text Descriptions"]
        MEL["Optional Melody (Audio)"]
    end

    subgraph "Output"
        AUD["Generated Audio"]
    end

    TXT --> MG
    MEL --> MG
    MG --> AUD
    
    classDef core fill:#f9f,stroke:#333,stroke-width:2px
```

MusicGen combines an audio compression model (typically EnCodec) with a language model to generate music. The compression model handles converting between audio waveforms and discrete tokens, while the language model generates sequences of these tokens conditioned on text descriptions and/or melody inputs.

Sources: [audiocraft/models/musicgen.py:40-54](), [docs/MUSICGEN.md:4-10]()

## Core Components

### MusicGen Class

The `MusicGen` class is the main interface for using the model, inheriting from `BaseGenModel`. It orchestrates the generation process by combining the compression model and language model components.

```mermaid
classDiagram
    BaseGenModel <|-- MusicGen
    BaseGenModel <|-- AudioGen
    
    class BaseGenModel {
        +CompressionModel compression_model
        +LMModel lm
        +set_generation_params()
        +generate()
    }
    
    class MusicGen {
        +get_pretrained(name)
        +set_generation_params()
        +generate_with_chroma()
        +_prepare_tokens_and_attributes()
        +_generate_tokens()
    }
    
    class AudioGen {
        +get_pretrained(name)
        +set_generation_params()
    }
```

The MusicGen class handles:

1. Loading pretrained models
2. Setting generation parameters
3. Processing input conditions (text, melody)
4. Managing the token generation process 
5. Converting between audio and tokens using the compression model

Sources: [audiocraft/models/musicgen.py:40-93](), [audiocraft/models/audiogen.py:23-62]()

### Compression Model (EnCodec)

EnCodec is an audio compression model that converts audio waveforms to discrete tokens and vice versa:

```mermaid
flowchart LR
    subgraph "EnCodec Model"
        direction TB
        ENC["Encoder"] --> Q["Quantizer"]
        Q --> DEC["Decoder"]
    end
    
    IN["Audio Waveform"] --> ENC
    Q -->|"Discrete Tokens"| TOKENS["Tokens for LM"]
    DEC --> OUT["Reconstructed Audio"]
    
    TOKENS -->|"After generation"| DEC
```

The compression model:
- Encodes audio into a sequence of quantized embeddings
- Organizes these embeddings into multiple parallel codebooks
- Provides methods to decode these tokens back to audio
- Operates at a specific frame rate (typically 50Hz) and sample rate (typically 32kHz)

Sources: [audiocraft/models/encodec.py:28-81](), [audiocraft/models/encodec.py:125-161]()

### Language Model

The language model component is responsible for generating sequences of discrete tokens:

```mermaid
flowchart TB
    subgraph "Language Model"
        CP["ConditioningProvider"] -->|"process conditions"| CF["ConditionFuser"]
        CF -->|"fuse with input"| TF["StreamingTransformer"]
        TF -->|"predict next tokens"| OUT["Output Logits"]
        
        PP["PatternProvider"] -->|"define interleaving"| TF
    end
    
    IN["Input Tokens"] --> TF
    COND["Text/Melody Conditions"] --> CP
    OUT -->|"sampling"| NEXT["Next Token Prediction"]
```

Key characteristics:
- Transformer-based architecture for autoregressive modeling
- Handles multiple streams of codebooks in parallel
- Processes conditioning inputs (text, melody)
- Supports classifier-free guidance for better conditioning
- Uses various sampling strategies (greedy, top-k, top-p)

Sources: [audiocraft/models/lm.py:120-249](), [audiocraft/models/lm.py:323-420]()

### Codebook Patterns

MusicGen uses patterns to manage the interleaving of multiple codebooks:

```mermaid
flowchart LR
    subgraph "Codebook Patterns"
        PP["CodebooksPatternProvider"] --> DP["DelayedPatternProvider"]
        PP --> PP2["ParallelPatternProvider"]
        PP --> UP["UnrolledPatternProvider"]
    end
    
    DP -->|"creates"| PT["Pattern"]
    PT -->|"defines interleaving"| SEQ["Sequence Structure"]
```

Codebook patterns define how multiple parallel streams of tokens are interleaved in the sequence, enabling the language model to predict them efficiently. The delayed pattern is particularly important for MusicGen as it allows predicting multiple codebooks in parallel with a small delay.

Sources: [audiocraft/modules/codebooks_patterns.py:21-81](), [audiocraft/modules/codebooks_patterns.py:272-303](), [audiocraft/modules/codebooks_patterns.py:305-337]()

## Generation Process

```mermaid
sequenceDiagram
    participant U as User
    participant MG as MusicGen
    participant CM as CompressionModel
    participant LM as LanguageModel
    
    U->>MG: Provide text description
    opt With melody
        U->>MG: Provide melody audio
    end
    
    MG->>MG: Prepare conditioning attributes
    
    opt With melody
        MG->>CM: Encode melody for conditioning
    end
    
    MG->>LM: Generate tokens with conditions
    
    loop Until complete
        LM->>LM: Predict next token
        Note over LM: Apply sampling strategy
    end
    
    MG->>CM: Decode tokens to audio
    MG->>U: Return generated audio
```

### Generation Flow

1. **Preparation**: The user provides text descriptions and optionally melody input
2. **Conditioning**: The model prepares conditioning attributes from text and/or melody
3. **Token Generation**: The language model generates tokens autoregressively
4. **Decoding**: The compression model decodes tokens back to audio

For extending generation beyond the model's context length, MusicGen uses a stride-based approach that generates music in chunks while maintaining continuity.

Sources: [audiocraft/models/musicgen.py:251-338](), [audiocraft/models/lm.py:420-587]()

### Generation Parameters

MusicGen supports several parameters for controlling the generation process:

| Parameter | Description | Default |
|-----------|-------------|---------|
| `use_sampling` | Use sampling instead of greedy decoding | `True` |
| `temperature` | Controls randomness (higher = more random) | `1.0` |
| `top_k` | Limits sampling to top k tokens | `250` |
| `top_p` | Nucleus sampling threshold (0 = disabled) | `0.0` |
| `cfg_coef` | Classifier-free guidance strength | `3.0` |
| `duration` | Duration of generated audio in seconds | `15.0` |
| `extend_stride` | Stride for extending generation | `18.0` |
| `two_step_cfg` | Two-step classifier-free guidance | `False` |

Sources: [audiocraft/models/musicgen.py:96-132]()

## Available Pretrained Models

MusicGen provides several pretrained models with different capabilities:

| Model Name | Size | Capabilities | HF Repository |
|------------|------|--------------|---------------|
| `facebook/musicgen-small` | 300M | Text-to-music | [Link](https://huggingface.co/facebook/musicgen-small) |
| `facebook/musicgen-medium` | 1.5B | Text-to-music | [Link](https://huggingface.co/facebook/musicgen-medium) |
| `facebook/musicgen-large` | 3.3B | Text-to-music | [Link](https://huggingface.co/facebook/musicgen-large) |
| `facebook/musicgen-melody` | 1.5B | Text-to-music, melody-to-music | [Link](https://huggingface.co/facebook/musicgen-melody) |
| `facebook/musicgen-style` | 1.5B | Text-and-style-to-music | [Link](https://huggingface.co/facebook/musicgen-style) |

Each model is available as a monaural version, and there are also stereo variants (`musicgen-stereo-*`).

Sources: [audiocraft/models/musicgen.py:31-37](), [audiocraft/models/musicgen.py:56-94](), [docs/MUSICGEN.md:50-61]()

## Usage Examples

### Loading a Pretrained Model

```python
from audiocraft.models import MusicGen

# Load a pretrained model (options: small, medium, large, melody)
model = MusicGen.get_pretrained('facebook/musicgen-melody')
```

### Text-to-Music Generation

```python
# Set the duration for generated audio (in seconds)
model.set_generation_params(duration=8)

# Generate music from text descriptions
descriptions = ['happy rock', 'energetic EDM', 'sad jazz']
wav = model.generate(descriptions)  # generates 3 samples
```

### Melody-Conditioned Generation

```python
import torchaudio

# Load a melody file
melody, sr = torchaudio.load('./melody.mp3')

# Generate using both text descriptions and melody
wav = model.generate_with_chroma(descriptions, melody[None].expand(3, -1, -1), sr)
```

### Custom Generation Parameters

```python
# Configure generation parameters for more control
model.set_generation_params(
    use_sampling=True,        # Use sampling instead of greedy decoding
    temperature=0.8,          # Lower temperature for more focused outputs
    top_k=250,                # Restrict sampling to top 250 tokens
    top_p=0.0,                # Don't use nucleus sampling
    cfg_coef=3.5,             # Stronger classifier-free guidance
    duration=16.0             # Generate 16 seconds of audio
)
```

Sources: [docs/MUSICGEN.md:67-87](), [docs/MUSICGEN.md:136-139]()

## Internal Generation Process

```mermaid
flowchart TD
    subgraph "Generation Pipeline"
        direction TB
        PREP["_prepare_tokens_and_attributes()"]
        GEN["_generate_tokens()"]
        AUDIO["generate_audio()"]
        
        PREP -->|"attributes, prompt_tokens"| GEN
        GEN -->|"generated tokens"| AUDIO
    end
    
    subgraph "Inputs"
        DESC["Text Descriptions"]
        PROMPT["Audio Prompt (optional)"]
        MEL["Melody (optional)"]
    end
    
    DESC --> PREP
    PROMPT --> PREP
    MEL --> PREP
    
    AUDIO --> OUT["Generated Audio"]
```

The internal generation process follows these steps:

1. `_prepare_tokens_and_attributes()`: Processes input conditions and prepares conditioning attributes
2. `_generate_tokens()`: Generates tokens using the language model with the prepared conditions
3. `generate_audio()`: Decodes the generated tokens back to audio using the compression model

For long-form generation beyond the model's context length, MusicGen employs a chunked generation approach using a sliding window with a specified stride length.

Sources: [audiocraft/models/musicgen.py:193-249](), [audiocraft/models/musicgen.py:251-338]()

## Limitations and Considerations

- The quality of generated music depends on the model size and the clarity of text descriptions
- Generation requires significant GPU memory (16GB+ recommended for medium-sized models)
- Long-form generation may have consistency issues at section boundaries
- Melody conditioning works best with clear, monophonic melodies
- The models were trained on specific music datasets which may limit stylistic diversity

Sources: [docs/MUSICGEN.md:24-35](), [docs/MUSICGEN.md:63-66]()

---

# Page: MusicGen-Style

# MusicGen-Style

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [assets/epic.wav](assets/epic.wav)
- [config/conditioner/style2music.yaml](config/conditioner/style2music.yaml)
- [config/solver/musicgen/musicgen_style_32khz.yaml](config/solver/musicgen/musicgen_style_32khz.yaml)
- [config/teams/labs.yaml](config/teams/labs.yaml)
- [demos/musicgen_style_app.py](demos/musicgen_style_app.py)
- [demos/musicgen_style_demo.ipynb](demos/musicgen_style_demo.ipynb)
- [docs/MUSICGEN_STYLE.md](docs/MUSICGEN_STYLE.md)
- [model_cards/MUSICGEN_STYLE_MODEL_CARD.md](model_cards/MUSICGEN_STYLE_MODEL_CARD.md)

</details>



MusicGen-Style is a text-and-audio-to-music generation model that extends the capabilities of [MusicGen](#2.1) by adding style conditioning. This system allows for controlled music generation guided by both textual descriptions and audio examples, enabling users to generate music that matches a specific style while following text prompts. This page documents the architecture, usage, and parameters of the MusicGen-Style system.

For information about the base MusicGen model without style conditioning, see [MusicGen](#2.1). For information about audio compression models used by MusicGen-Style, see [EnCodec and Compression Models](#3.1).

## Architecture Overview

MusicGen-Style builds upon the MusicGen architecture by introducing a style conditioner that extracts features from audio examples. These features are used alongside text conditioning to guide the generation process.

```mermaid
flowchart TD
    A["Input: Text Description"] --> C["Text Conditioner (T5)"]
    B["Input: Audio Style Example"] --> D["Style Conditioner (MERT)"]
    
    C --> E["Conditional Embeddings"]
    D --> E
    
    E --> F["Transformer LM"]
    
    G["EnCodec Tokenizer"] --> H["Audio Tokens"]
    H --> F
    
    F --> I["Generated Tokens"]
    I --> J["EnCodec Decoder"]
    J --> K["Generated Audio"]
    
    I --> L["MultiBand Diffusion (Optional)"]
    L --> K
    
    subgraph "Double CFG"
        M["Null Conditioning (l_∅)"]
        N["Style-only (l_style)"]
        O["Text+Style (l_text,style)"]
        
        M --> P["Combined Logits"]
        N --> P
        O --> P
    end
    
    P --> F
```

Sources: 
- [docs/MUSICGEN_STYLE.md:1-27]()
- [model_cards/MUSICGEN_STYLE_MODEL_CARD.md:11-13]()
- [demos/musicgen_style_app.py:97-127]()

### Style Conditioner Architecture

The style conditioner is a key component that extracts musical style information from audio examples. It uses MERT (Music Encodings with Residual Transformers) as the feature extractor and processes the audio through a quantization pipeline.

```mermaid
flowchart LR
    A["Audio Style Input"] --> B["MERT Feature Extractor"]
    B --> C["RVQ (Residual Vector Quantization)"]
    C --> D["Downsampling (DS Factor)"]
    D --> E["Quantized Style Embeddings"]
    
    F["Parameter: eval_q"] --> C
    G["Parameter: excerpt_length"] --> H["Audio Segment Selection"]
    H --> A
    
    E --> I["Style Conditioning for LM"]
```

Sources:
- [config/conditioner/style2music.yaml:24-45]()
- [demos/musicgen_style_app.py:82-89]()
- [demos/musicgen_style_demo.ipynb:143-147]()

## Generation Modes

MusicGen-Style supports three primary generation modes, each with specific conditioning mechanisms.

### Text-to-Music Generation

In this mode, MusicGen-Style functions similar to the base MusicGen model, generating music based on textual descriptions only.

```python
model = MusicGen.get_pretrained('facebook/musicgen-style')

model.set_generation_params(
    duration=8,
    use_sampling=True, 
    top_k=250,
    cfg_coef=3.,
    cfg_coef_beta=None  # No double CFG for text-only
)

descriptions = ['disco beat', 'energetic EDM', 'funky groove']
wav = model.generate(descriptions)
```

Sources:
- [docs/MUSICGEN_STYLE.md:41-64]()
- [demos/musicgen_style_demo.ipynb:88-111]()

### Style-to-Music Generation

This mode generates music that matches the style of a provided audio example, without text conditioning.

```python
model.set_style_conditioner_params(
    eval_q=1,  # Level of quantization (1-6)
    excerpt_length=3.,  # Length in seconds used from the audio example
)

# Load audio example
melody, sr = torchaudio.load('./audio_example.mp3')

# Generate with style conditioning only
wav = model.generate_with_chroma(
    descriptions=[None, None, None],  # No text descriptions
    melody_wavs=melody.expand(3, -1, -1),
    melody_sample_rate=sr
)
```

Sources:
- [docs/MUSICGEN_STYLE.md:66-100]()
- [demos/musicgen_style_demo.ipynb:130-160]()

### Text-and-Style-to-Music Generation

This mode combines both text and style conditioning, using double Classifier Free Guidance (CFG) to balance their influence.

```python
model.set_generation_params(
    duration=8,
    use_sampling=True, 
    top_k=250,
    cfg_coef=3.,  # Alpha coefficient
    cfg_coef_beta=5.  # Beta coefficient for double CFG
)

model.set_style_conditioner_params(
    eval_q=1,
    excerpt_length=3.
)

# Load audio example
melody, sr = torchaudio.load('./audio_example.mp3')

# Generate with both text and style conditioning
descriptions = ["8-bit video game music", "Chill lofi remix"]
wav = model.generate_with_chroma(
    descriptions=descriptions,
    melody_wavs=melody.expand(2, -1, -1),
    melody_sample_rate=sr
)
```

Sources:
- [docs/MUSICGEN_STYLE.md:102-140]()
- [demos/musicgen_style_demo.ipynb:180-215]()

## Double Classifier Free Guidance

MusicGen-Style introduces a novel "double CFG" mechanism for balancing text and style conditioning. This is particularly important for text-and-style-to-music generation, as simple CFG tends to favor style over text conditioning.

The double CFG formula is:

```
l_double_CFG = l_∅ + α [l_style + β(l_text,style - l_style) - l_∅]
```

Where:
- `l_∅` are the logits with null conditioning
- `l_style` are the logits with style-only conditioning
- `l_text,style` are the logits with both text and style conditioning
- `α` is the CFG coefficient (cfg_coef)
- `β` is the double CFG coefficient (cfg_coef_beta)

When β = 1, this reduces to standard CFG. Higher β values increase the influence of text conditioning.

Sources:
- [docs/MUSICGEN_STYLE.md:115-119]()
- [demos/musicgen_style_app.py:271-274]()
- [demos/musicgen_style_demo.ipynb:167-172]()

## Generation Parameters

MusicGen-Style exposes several parameters for controlling the generation process:

| Parameter | Description | Default | Range |
|-----------|-------------|---------|-------|
| `duration` | Length of generated audio in seconds | 10 | 1-120 |
| `use_sampling` | Whether to use sampling vs. argmax decoding | True | True/False |
| `top_k` | Number of highest probability tokens to keep for sampling | 250 | ≥0 |
| `top_p` | Nucleus sampling probability threshold | 0 | 0-1 |
| `temperature` | Softmax temperature parameter | 1.0 | ≥0 |
| `cfg_coef` (α) | Classifier Free Guidance coefficient | 3.0 | Typically 1-5 |
| `cfg_coef_beta` (β) | Double CFG coefficient (only used with double CFG) | 5.0 | 1-9 |
| `eval_q` | Number of RVQ levels used by style conditioner | 3 | 1-6 |
| `excerpt_length` | Length in seconds used from audio example | 3.0 | 1.5-4.5 |

Sources:
- [demos/musicgen_style_app.py:265-275]()
- [docs/MUSICGEN_STYLE.md:50-67]()
- [docs/MUSICGEN_STYLE.md:115-129]()
- [demos/musicgen_style_demo.ipynb:33-50]()

## Parameter Selection Guidelines

### Style Conditioning Control

- **eval_q**: Controls how much style information is used
  - Lower values (1-2): Less adherence to audio style
  - Higher values (5-6): Stronger adherence to audio style
  - Recommended starting point: 3

- **excerpt_length**: Controls how much of the audio example is used
  - Must be between 1.5 and 4.5 seconds
  - Longer excerpts may capture more style elements
  - Recommended: 3.0 seconds

### Text vs. Style Balance

- For text-only generation:
  - Use `model.generate()` with `cfg_coef=3.0` and `cfg_coef_beta=None`

- For style-only generation:
  - Use `model.generate_with_chroma()` with `descriptions=[None]`, `cfg_coef=3.0`, and `cfg_coef_beta=None`

- For text-and-style generation:
  - Use `model.generate_with_chroma()` with text descriptions and audio example
  - Enable double CFG by setting `cfg_coef_beta` to a value > 1
  - Lower `cfg_coef_beta` if the model adheres too much to text
  - Raise `cfg_coef_beta` if the model adheres too much to style
  - Recommended starting point: `cfg_coef=3.0`, `cfg_coef_beta=5.0`

Sources:
- [docs/MUSICGEN_STYLE.md:115-119]()
- [demos/musicgen_style_app.py:305-317]()
- [demos/musicgen_style_demo.ipynb:187-197]()

## Implementation Details

### Model Architecture

MusicGen-Style consists of:
- An EnCodec model for audio tokenization
- A 1.5B parameter transformer-based autoregressive language model
- A T5-based text conditioner
- A MERT-based style conditioner

The style conditioner extracts features from audio examples using MERT (Music Encodings with Residual Transformers) and processes them through a quantization pipeline to create discrete representations.

Sources:
- [model_cards/MUSICGEN_STYLE_MODEL_CARD.md:11-13]()
- [config/conditioner/style2music.yaml:24-45]()

### Training Configuration

MusicGen-Style was trained using:
- 16K hours of licensed music from Meta Music Initiative, Shutterstock and Pond5
- Mono-channel audio at 32kHz sample rate
- EnCodec for audio tokenization with a stride of 640 (50 frames/second)
- Text and audio style conditioning with various dropout strategies
- Fully Sharded Data Parallel (FSDP) for distributed training

Sources:
- [docs/MUSICGEN_STYLE.md:10-12]()
- [config/solver/musicgen_style_32khz.yaml:1-58]()
- [model_cards/MUSICGEN_STYLE_MODEL_CARD.md:32-33]()

## Demo Applications

MusicGen-Style can be accessed through:

1. A Jupyter notebook demo:
   - Located at `demos/musicgen_style_demo.ipynb`
   - Provides code examples for all three generation modes

2. A Gradio web interface:
   - Run using `python -m demos.musicgen_style_app --share`
   - Provides a user-friendly interface to experiment with all parameters

Sources:
- [docs/MUSICGEN_STYLE.md:26-30]()
- [demos/musicgen_style_app.py:234-331]()
- [demos/musicgen_style_demo.ipynb:1-216]()

## Limitations and Considerations

- The model cannot generate realistic vocals
- It was trained with English descriptions and may not perform well with other languages
- Performance varies across music styles and cultures
- Sometimes generates songs that end in silence
- May require prompt engineering to get satisfactory results
- The available model size is 1.5B parameters (medium)

Sources:
- [model_cards/MUSICGEN_STYLE_MODEL_CARD.md:42-54]()
- [docs/MUSICGEN_STYLE.md:34-36]()

## Conclusion

MusicGen-Style provides powerful capabilities for generating music conditioned on both text descriptions and audio style examples. The double CFG mechanism allows for balanced influence between text and style conditioning, enabling fine-grained control over the generation process. By adjusting parameters such as `eval_q`, `excerpt_length`, `cfg_coef`, and `cfg_coef_beta`, users can control how closely the generated music follows the provided text descriptions and audio style examples.

---

# Page: MAGNeT

# MAGNeT

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [audiocraft/grids/magnet/magnet_32khz.py](audiocraft/grids/magnet/magnet_32khz.py)
- [audiocraft/models/lm_magnet.py](audiocraft/models/lm_magnet.py)
- [demos/magnet_demo.ipynb](demos/magnet_demo.ipynb)
- [docs/MAGNET.md](docs/MAGNET.md)

</details>



## Purpose and Scope

This document provides technical documentation for MAGNeT (Masked Audio Generation using a Single Non-Autoregressive Transformer), a text-to-audio generation model in the AudioCraft framework. MAGNeT is designed for high-quality generation of music and sound effects based on text descriptions, using a non-autoregressive approach. For information about autoregressive audio generation models, see [MusicGen](#2.1) or [JASCO](#2.4).

## Overview

MAGNeT is a non-autoregressive transformer-based model for text-to-audio generation. Unlike autoregressive models that generate tokens sequentially, MAGNeT generates all tokens in parallel and refines them through an iterative masked prediction process. This approach enables efficient generation of longer audio sequences while maintaining coherence and quality.

The model works with a discrete representation of audio obtained through the EnCodec tokenizer and uses a specialized language model (`MagnetLMModel`) for token prediction.

Sources: [docs/MAGNET.md:1-9](), [audiocraft/models/lm_magnet.py:26-36]()

## Architecture

```mermaid
flowchart TD
    subgraph "MAGNeT Core Architecture"
        A["Text Description"] --> B["Conditioning System"]
        B --> C["MagnetLMModel"]
        
        C --> D["Iterative Masked Prediction"]
        
        D --> E["Generated Discrete Tokens"]
        E --> F["EnCodec Decoder"]
        F --> G["Generated Audio"]
        
        H["EnCodec Encoder"] -.-> I["Audio Tokens"] -.-> C
    end
    
    subgraph "MagnetLMModel Components"
        D --> J["Span Masking"]
        J --> K["Token Prediction"]
        K --> L["Score Computation"]
        L --> M["Mask Update"]
        M --> J
    end
    
    style A fill:#f5f5f5,stroke:#333
    style G fill:#f5f5f5,stroke:#333
```

MAGNeT uses a non-autoregressive transformer architecture that iteratively refines token predictions through a masking and prediction process. The model first masks a portion of the discrete audio tokens, then predicts the masked tokens based on the unmasked context and text conditioning. This process is repeated for multiple iterations, gradually reducing the masking rate.

Unlike autoregressive models that generate one token at a time, MAGNeT generates all tokens in parallel and iteratively refines them, which can be more efficient for longer sequences.

Sources: [audiocraft/models/lm_magnet.py:26-47](), [docs/MAGNET.md:6-9]()

## MagnetLMModel

The core of MAGNeT is the `MagnetLMModel` class which extends the base `LMModel`. This specialized language model implements the non-autoregressive masked prediction approach.

Key components of `MagnetLMModel`:

- **subcodes_context**: Controls the context window size for attention in codebooks beyond the first one
- **span_len**: Determines the length of masking spans (consecutive tokens masked together)
- **Attention masking**: Different attention patterns for different codebook levels

Sources: [audiocraft/models/lm_magnet.py:26-116]()

## Generation Process

```mermaid
flowchart TD
    subgraph "MAGNeT Generation Pipeline"
        A["Text Prompt"] --> B["Text Conditioner"]
        B --> C{"Classifier-Free Guidance"}
        
        D["Initial Masked Tokens"] --> E["MagnetLMModel Prediction"]
        
        C --> E
        
        E --> F["Token Scoring"]
        F --> G["Mask Least Probable Tokens"]
        G --> H{"More\nIterations?"}
        H -->|"Yes"| E
        H -->|"No"| I["Final Generated Tokens"]
        
        I --> J["EnCodec Decoder"]
        J --> K["Generated Audio"]
    end
    
    style A fill:#f5f5f5,stroke:#333
    style K fill:#f5f5f5,stroke:#333
```

MAGNeT's generation follows these steps:

1. **Initialization**: Start with a sequence of mask tokens or with an audio prompt
2. **Iterative Decoding**:
   - For each codebook level (stage):
     - Run multiple decoding steps with gradually decreasing mask probabilities
     - Score token probabilities and mask the least probable tokens/spans
     - Predict new values for masked positions
     - Update scores based on new predictions
   - Move to the next codebook level and repeat

The generation involves hyperparameters like temperature, top-k/top-p sampling, and classifier-free guidance coefficients that control the generation process.

Sources: [audiocraft/models/lm_magnet.py:117-262](), [audiocraft/models/lm_magnet.py:263-311]()

## Span Masking Approaches

MAGNeT offers two span masking arrangements:

1. **Non-overlapping spans** (`'nonoverlap'`): Divides the sequence into non-overlapping chunks of length `span_len`
2. **Overlapping spans** (`'stride1'`): Creates overlapping spans with stride 1, allowing for more granular updates

The masking approach is controlled by the `span_arrangement` parameter and affects how tokens are selected for masking during the iterative refinement process.

Sources: [audiocraft/models/lm_magnet.py:312-372](), [audiocraft/models/lm_magnet.py:442-500]()

## Pretrained Models

MAGNeT offers several pretrained models for different use cases:

| Model | Parameters | Duration | Purpose | Hugging Face Hub |
|-------|------------|----------|---------|------------------|
| `facebook/magnet-small-10secs` | 300M | 10 seconds | Text to music | Yes |
| `facebook/magnet-medium-10secs` | 1.5B | 10 seconds | Text to music | Yes |
| `facebook/magnet-small-30secs` | 300M | 30 seconds | Text to music | Yes |
| `facebook/magnet-medium-30secs` | 1.5B | 30 seconds | Text to music | Yes |
| `facebook/audio-magnet-small` | 300M | 10 seconds | Text to sound effects | Yes |
| `facebook/audio-magnet-medium` | 1.5B | 10 seconds | Text to sound effects | Yes |

The models require a GPU with at least 16GB of memory, especially for the medium-sized variants.

Sources: [docs/MAGNET.md:34-44](), [demos/magnet_demo.ipynb:11-17](), [demos/magnet_demo.ipynb:116-122]()

## Generation Parameters

MAGNeT's generation behavior can be controlled through several parameters:

| Parameter | Description | Default |
|-----------|-------------|---------|
| `use_sampling` | Use sampling methods (vs. argmax) | `True` |
| `top_k` | Number of highest probability tokens to consider | `0` (disabled) |
| `top_p` | Cumulative probability threshold | `0.9` |
| `temperature` | Controls randomness of sampling | `3.0` |
| `max_cfg_coef` | Initial coefficient for classifier-free guidance | `10.0` |
| `min_cfg_coef` | Final coefficient for classifier-free guidance | `1.0` |
| `decoding_steps` | Number of iterations per codebook | `[20, 10, 10, 10]` |
| `span_arrangement` | Masking scheme (`'nonoverlap'` or `'stride1'`) | `'stride1'` |

These parameters allow fine control over the generation process, affecting aspects like diversity, coherence, and text-conditioning strength.

Sources: [demos/magnet_demo.ipynb:35-47](), [audiocraft/models/lm_magnet.py:152-167]()

## Usage Example

Here's how to use MAGNeT for text-to-music generation:

```python
from audiocraft.models import MAGNeT
from audiocraft.data.audio import audio_write

# Load a pretrained model
model = MAGNeT.get_pretrained('facebook/magnet-small-10secs')

# Set generation parameters
model.set_generation_params(
    use_sampling=True,
    top_k=0,
    top_p=0.9,
    temperature=3.0,
    max_cfg_coef=10.0,
    min_cfg_coef=1.0,
    span_arrangement='stride1'
)

# Generate audio from text descriptions
descriptions = ['80s electronic track with melodic synthesizers', 
                'Rock with saturated guitars and heavy bass line']
outputs = model.generate(descriptions=descriptions, progress=True)

# Save the generated audio
for idx, audio in enumerate(outputs):
    audio_write(f'generated_{idx}', audio, model.compression_model.sample_rate, 
                strategy="loudness", loudness_compressor=True)
```

Sources: [demos/magnet_demo.ipynb:25-102](), [docs/MAGNET.md:48-60]()

## Differences Between Music and Sound Effects Models

MAGNeT offers models specialized for two distinct audio domains:

1. **Music Generation Models**:
   - Generate musical compositions based on textual descriptions
   - Trained on licensed music datasets
   - Support generation of 10-second or 30-second music samples

2. **Sound Effects Models** (Audio-MAGNeT):
   - Generate non-musical sound effects described by text
   - Typically use slightly different generation parameters
   - Currently support generation of 10-second sound effect samples

The recommended generation parameters differ slightly between music and sound effect models, with sound effect models typically using higher temperature and classifier-free guidance values.

Sources: [demos/magnet_demo.ipynb:113-157](), [docs/MAGNET.md:84-87]()

## Training Infrastructure

```mermaid
flowchart TD
    subgraph "MAGNeT Training Pipeline"
        A["MagnetSolver"] --> B["EnCodec Tokenizer"]
        A --> C["Text Conditioning"]
        
        D["Audio Dataset"] --> B
        D --> C
        
        B --> E["Discrete Tokens"]
        C --> F["Text Embeddings"]
        
        E --> G["Span Masking"]
        F --> G
        
        G --> H["MagnetLMModel"]
        H --> I["Loss Computation"]
        I --> J["Model Update"]
        J --> G
    end
    
    style D fill:#f5f5f5,stroke:#333
```

MAGNeT is trained using the `MagnetSolver` which implements a masked token prediction task. The training process involves:

1. Tokenizing audio using a pretrained EnCodec model
2. Creating text embeddings from descriptive text
3. Applying the masking strategy to the token sequences
4. Training the model to predict the masked tokens

The training configurations are available in the AudioCraft repository, with specific settings for music and sound effect models.

Sources: [docs/MAGNET.md:66-75](), [audiocraft/grids/magnet/magnet_32khz.py:11-47]()

## Implementation Details

### Restricted Context Attention

MAGNeT uses a specialized attention mechanism for codebooks beyond the first one. This "restricted context attention" limits the attention span to a fixed window size determined by `subcodes_context`, allowing the model to focus on local patterns while maintaining computational efficiency.

### Classifier-Free Guidance

MAGNeT uses classifier-free guidance during generation, with annealing coefficients that gradually decrease from `max_cfg_coef` to `min_cfg_coef` during the iterative process. This approach strengthens the text conditioning while maintaining audio quality.

### Temperature Annealing

The model can optionally use temperature annealing during generation, gradually reducing the temperature parameter to make sampling more deterministic in later iterations.

Sources: [audiocraft/models/lm_magnet.py:48-68](), [audiocraft/models/lm_magnet.py:386-394]()

## Integration with AudioCraft

MAGNeT is one of the core generation models in the AudioCraft framework, alongside MusicGen, AudioGen, and JASCO. It shares components like the EnCodec tokenizer and the conditioning system with other models, but implements a distinct non-autoregressive generation approach.

The model can be used through:
1. The Python API (`audiocraft.models.MAGNeT`)
2. The Gradio demo application (`demos.magnet_app`)
3. A Jupyter notebook interface (`demos/magnet_demo.ipynb`)

Sources: [docs/MAGNET.md:28-32]()

---

# Page: JASCO

# JASCO

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/actions/audiocraft_build/action.yml](.github/actions/audiocraft_build/action.yml)
- [audiocraft/modules/jasco_conditioners.py](audiocraft/modules/jasco_conditioners.py)
- [demos/jasco_demo.ipynb](demos/jasco_demo.ipynb)
- [docs/JASCO.md](docs/JASCO.md)
- [jasco_demo.ipynb](jasco_demo.ipynb)
- [setup.py](setup.py)

</details>



## Overview

JASCO (Joint Audio and Symbolic Conditioning) is a temporally controlled text-to-music generation model within the AudioCraft framework. JASCO extends beyond basic text-to-music generation by enabling fine-grained control over music generation through multiple conditioning signals including chord progressions, drums patterns, and melodic contours.

This document covers the JASCO model architecture, its specialized conditioning systems, available pretrained models, and usage examples. For information about other audio generation models in AudioCraft, see [Core Models](#2).

Sources: [docs/JASCO.md:1-10]()

## Architecture and Components

JASCO follows the general AudioCraft generation model architecture while implementing specialized conditioning systems for musical control.

### JASCO Model Architecture

```mermaid
flowchart TB
    subgraph "JASCO Architecture"
        A["JASCO Model"] --> B["EnCodec Encoder"]
        A --> C["Flow Matching LM"]
        
        D["Text Prompts"] --> G["Text Conditioner"]
        E["Chord Sequence"] --> H["ChordsEmbConditioner"]
        F["Melody Matrix"] --> I["MelodyConditioner"]
        J["Drum Audio"] --> K["DrumsConditioner"]
        
        G --> L["Conditioning Fuser"]
        H --> L
        I --> L
        K --> L
        
        L --> C
        
        M["Audio Input"] --> B
        B --> N["Audio Tokens"]
        N --> C
        C --> O["Generated Tokens"]
        O --> P["EnCodec Decoder"]
        P --> Q["Generated Audio"]
    end
    
    style A stroke-width:2px
    style C stroke-width:2px
    style L stroke-width:2px
```

JASCO is built on the Flow Matching paradigm rather than autoregressive generation, enabling it to directly model the entire audio sequence with all temporal controls applied simultaneously. The model receives both global text conditioning and local temporal controls (chords, melody, drums) which are processed through specialized conditioners before being fused and passed to the generation model.

Sources: [docs/JASCO.md:5-8]()

### Conditioning Systems

JASCO implements several specialized conditioners for different types of musical control:

```mermaid
classDiagram
    BaseConditioner <|-- MelodyConditioner
    BaseConditioner <|-- ChordsEmbConditioner
    WaveformConditioner <|-- DrumsConditioner
    ConditioningProvider <|-- JascoConditioningProvider
    
    class BaseConditioner {
        +dim: int
        +output_dim: int
        +tokenize(x)
        +forward(x)
    }
    
    class MelodyConditioner {
        +card: int
        +out_dim: int
        +device: torch.device
        +tokenize(x: SymbolicCondition)
        +forward(x: SymbolicCondition)
    }
    
    class ChordsEmbConditioner {
        +card: int
        +out_dim: int
        +device: torch.device
        +emb: nn.Embedding
        +tokenize(x: SymbolicCondition)
        +forward(x: SymbolicCondition)
    }
    
    class DrumsConditioner {
        +sample_rate: int
        +demucs: DemucsModel
        +stem_idx: int
        +blurring_factor: int
        +_get_drums_stem(wav, sample_rate)
        +_extract_coarse_drum_codes(wav, sample_rate)
        +tokenize(x: WavCondition)
    }
    
    class JascoConditioningProvider {
        +null_chord: int
        +sequence_len: int
        +melody_dim: int
        +tokenize(inputs: List[ConditioningAttributes])
        +_collate_symbolic(samples, conditioner_keys)
    }
```

1. **MelodyConditioner**: Processes a pre-computed melody salience matrix that represents pitch information over time
2. **ChordsEmbConditioner**: Embeds chord symbols from a chord vocabulary into a continuous embedding space
3. **DrumsConditioner**: Extracts drum patterns from audio samples using source separation
4. **JascoConditioningProvider**: Manages all conditioning types and combines them for the model

Sources: [audiocraft/modules/jasco_conditioners.py:15-82](), [audiocraft/modules/jasco_conditioners.py:216-300]()

## Available Pretrained Models

JASCO is available in several pretrained configurations with different capabilities and model sizes:

| Model Name | Parameters | Conditioning Types | Duration |
|------------|------------|-------------------|----------|
| facebook/jasco-chords-drums-400M | 400M | Text, chords, drums | 10 seconds |
| facebook/jasco-chords-drums-1B | 1B | Text, chords, drums | 10 seconds |
| facebook/jasco-chords-drums-melody-400M | 400M | Text, chords, drums, melody | 10 seconds |
| facebook/jasco-chords-drums-melody-1B | 1B | Text, chords, drums, melody | 10 seconds |

Sources: [docs/JASCO.md:36-39]()

## Usage and API

### Basic Usage

JASCO provides a simple API for generation with different conditioning types:

```python
from audiocraft.models import JASCO

# Initialize model
model = JASCO.get_pretrained('facebook/jasco-chords-drums-400M', 
                             chords_mapping_path='../assets/chord_to_index_mapping.pkl')

# Configure generation parameters
model.set_generation_params(
    cfg_coef_all=5.0,
    cfg_coef_txt=0.0
)

# Define conditions
text = "Strings, woodwind, orchestral, symphony."
chords = [('C', 0.0), ('D', 2.0), ('F', 4.0), ('Ab', 6.0), ('Bb', 7.0), ('C', 8.0)]

# Generate music
output = model.generate_music(descriptions=[text], chords=chords, progress=True)
```

Sources: [docs/JASCO.md:42-64](), [demos/jasco_demo.ipynb:19-30]()

### Generation Parameters

JASCO's generation behavior can be controlled through these parameters:

| Parameter | Description | Default |
|-----------|-------------|---------|
| cfg_coef_all | Coefficient for classifier-free guidance (fully conditional term) | 5.0 |
| cfg_coef_txt | Coefficient for text-specific classifier-free guidance | 0.0 |
| euler | Use Euler solver instead of dynamic solver | False |
| euler_steps | Number of steps for Euler solver | 50 |

Sources: [demos/jasco_demo.ipynb:36-44](), [demos/jasco_demo.ipynb:318]()

### Conditioning Options

JASCO supports several conditioning inputs that can be used independently or in combination:

#### Text Conditioning

```python
# Text-only generation
output = model.generate(descriptions=[text], progress=True)
```

#### Chords Conditioning

Chords are specified as a list of tuples with (chord_name, start_time_in_seconds):

```python
# Chord progression specification
chords = [('C', 0.0), ('D', 2.0), ('F', 4.0), ('Ab', 6.0), ('Bb', 7.0), ('C', 8.0)]
output = model.generate_music(descriptions=[text], chords=chords, progress=True)
```

#### Drums Conditioning

Drum conditioning uses audio input:

```python
# Load drum audio
drums_waveform, sr = torchaudio.load("drums_pattern.mp3")

# Generate with drums conditioning
output = model.generate_music(
    descriptions=[text],
    drums_wav=drums_waveform,
    drums_sample_rate=sr,
    progress=True
)
```

#### Combined Conditioning

All conditioning types can be used together:

```python
# Generate with text, chords, drums, and melody conditioning
output = model.generate_music(
    descriptions=[text],
    chords=chords,
    drums_wav=drums_wav,
    drums_sample_rate=sr,
    melody_salience_matrix=melody,
    progress=True
)
```

Sources: [demos/jasco_demo.ipynb:65-328]()

## Training and Fine-tuning

JASCO uses the JascoSolver for training, which implements a conditional flow matching objective over continuous latents extracted from a pretrained EnCodec model.

### Fine-tuning Existing Models

You can fine-tune JASCO models using the Dora framework:

```bash
# Fine-tune a pretrained JASCO model
dora run solver=jasco/chords_drums model/lm/model_scale=small \
    continue_from=//pretrained/facebook/jasco-chords-drums-400M \
    conditioner=jasco_chords_drums
```

When fine-tuning, ensure you select parameters compatible with the model you're continuing from, particularly the `conditioner` and `model/lm/model_scale`.

Sources: [docs/JASCO.md:133-154]()

### Data Preprocessing

JASCO requires specialized preprocessing for its conditioning signals:

1. **Chords Conditioning**: Requires extraction of chord information using external tools
2. **Melody Conditioning**: Requires preprocessing to generate salience maps using DeepSalience

Sources: [docs/JASCO.md:73-119]()

## Integration with AudioCraft

```mermaid
flowchart LR
    subgraph "AudioCraft Core Models"
        A["BaseGenModel"] --> B["MusicGen"]
        A --> C["AudioGen"]
        A --> D["MAGNeT"]
        A --> E["JASCO"]
    end
    
    subgraph "Conditioning Systems"
        F["ConditioningProvider"] --> G["JascoConditioningProvider"]
        G --> H["MelodyConditioner"]
        G --> I["ChordsEmbConditioner"]
        G --> J["DrumsConditioner"]
    end
    
    subgraph "Training Infrastructure"
        K["StandardSolver"] --> L["JascoSolver"]
    end
    
    E --- G
    E --- L
    
    style E stroke-width:2px
    style G stroke-width:2px
    style L stroke-width:2px
```

JASCO integrates with the broader AudioCraft framework as a specialized music generation model. It shares the core architecture with other generation models while implementing its own conditioning approaches and training methodology.

Sources: System diagrams provided at the beginning of the assignment

## Demo Applications

JASCO provides two demo interfaces:

1. A Gradio web interface: `python -m demos.jasco_app`
2. A Jupyter notebook: `demos/jasco_demo.ipynb`

The demos showcase different conditioning capabilities, from text-only generation to fully-controlled generation with text, chords, drums, and melody.

Sources: [docs/JASCO.md:27-31](), [demos/jasco_demo.ipynb:1-352]()

---

# Page: MultiBand Diffusion

# MultiBand Diffusion

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [assets/epic.wav](assets/epic.wav)
- [audiocraft/models/loaders.py](audiocraft/models/loaders.py)
- [audiocraft/models/multibanddiffusion.py](audiocraft/models/multibanddiffusion.py)
- [demos/musicgen_style_app.py](demos/musicgen_style_app.py)
- [demos/musicgen_style_demo.ipynb](demos/musicgen_style_demo.ipynb)

</details>



## Purpose and Scope

MultiBand Diffusion (MBD) is a high-quality audio decoding system that converts discrete tokens from a compression model into high-fidelity audio waveforms. It serves as an optional decoder in AudioCraft to enhance the audio quality of outputs from models like MusicGen, offering improved audio fidelity compared to the default GAN-based decoders, particularly for transient sounds like cymbals, snares, and crashes.

This page documents the MultiBand Diffusion component within AudioCraft, its architecture, and how it integrates with other models in the system. For information about the compression models used for tokenization, see [EnCodec and Compression Models](#3.1).

Sources: [audiocraft/models/multibanddiffusion.py:7-10]()

## Architecture Overview

MultiBand Diffusion consists of multiple diffusion models that each handle different frequency bands of the audio signal. This multi-band approach allows for more detailed reconstruction of complex audio.

```mermaid
flowchart TD
    subgraph "AudioCraft Model"
        A["DiscreteTokens"]
    end

    subgraph "MultiBand Diffusion System"
        B["MultiBandDiffusion"] --> C["DiffusionProcess 1"]
        B --> D["DiffusionProcess 2"]
        B --> E["DiffusionProcess N"]
        B --> F["Codec Model"]
        
        C --> G["DiffusionUnet 1"]
        D --> H["DiffusionUnet 2"]
        E --> I["DiffusionUnet N"]
        
        G --> J["NoiseSchedule 1"]
        H --> K["NoiseSchedule 2"]
        I --> L["NoiseSchedule N"]
    end
    
    A --> B
    B --> M["High-Quality Audio"]
```

The architecture consists of two main components:

1. **DiffusionProcess**: Handles the sampling for a single diffusion model, applying a noise schedule to gradually convert noise into audio for a specific frequency band.

2. **MultiBandDiffusion**: Coordinates multiple DiffusionProcess instances, each handling different frequency bands, and combines their outputs to generate the final audio.

Sources: [audiocraft/models/multibanddiffusion.py:25-46](), [audiocraft/models/multibanddiffusion.py:48-57]()

## Integration with AudioCraft Models

MultiBand Diffusion serves as an optional post-processing step for models like MusicGen, enhancing the quality of generated audio.

```mermaid
sequenceDiagram
    participant Model as "MusicGen/MAGNeT"
    participant Encoder as "EnCodec Encoder"
    participant LM as "Language Model"
    participant Decoder as "EnCodec Decoder"
    participant MBD as "MultiBand Diffusion"
    
    Model->>Encoder: Audio prompt
    Encoder->>LM: Discrete tokens
    LM->>Model: Generated tokens
    
    alt Default decoding
        Model->>Decoder: Tokens
        Decoder->>Model: Audio (standard quality)
    else MBD decoding
        Model->>Decoder: Tokens
        Decoder->>Model: Audio (standard quality)
        Model->>MBD: Tokens
        MBD->>Model: Enhanced audio
    end
```

Sources: [demos/musicgen_style_app.py:139-145](), [demos/musicgen_style_demo.ipynb:20-26]()

## MultiBand Diffusion Models

AudioCraft provides two pre-trained MultiBand Diffusion models:

### MusicGen-specific Models

The `get_mbd_musicgen` static method loads diffusion models specifically trained for MusicGen. These models are optimized for the 32kHz sample rate used by MusicGen and are designed to work with its token structure.

```python
mbd = MultiBandDiffusion.get_mbd_musicgen()
```

Sources: [audiocraft/models/multibanddiffusion.py:65-78]()

### 24kHz Models

The `get_mbd_24khz` static method loads models for general-purpose 24kHz audio. These models can be configured with different bandwidths and number of quantizers.

```python
mbd = MultiBandDiffusion.get_mbd_24khz(bw=3.0, n_q=4)
```

Sources: [audiocraft/models/multibanddiffusion.py:81-110]()

## Using MultiBand Diffusion

### With MusicGen and MusicGen-Style

MultiBand Diffusion can be used with MusicGen by setting the `return_tokens` parameter to `True` when generating audio, and then passing these tokens to the MultiBand Diffusion model:

```python
# Load models
model = MusicGen.get_pretrained('facebook/musicgen-style')
mbd = MultiBandDiffusion.get_mbd_musicgen()

# Generate with MusicGen (returning tokens)
outputs = model.generate(descriptions, return_tokens=True)

# Apply MultiBand Diffusion to enhance audio quality
out_diffusion = mbd.tokens_to_wav(outputs[1])
```

Sources: [demos/musicgen_style_demo.ipynb:109-113](), [demos/musicgen_style_app.py:139-145]()

## Key Processes

### Token to Waveform Conversion

The `tokens_to_wav` method is the main entry point for converting discrete tokens into high-quality audio waveforms:

```mermaid
flowchart LR
    A["Discrete Tokens"] --> B["codec_model.decode"]
    A --> C["get_emb"]
    C --> D["generate"]
    B --> E["re_eq"]
    D --> E
    E --> F["Enhanced Audio"]
```

This process:
1. Decodes tokens using the compression model to get the baseline audio
2. Extracts latent embeddings from the tokens
3. Generates improved audio using diffusion models
4. Re-equalizes the diffusion output to match the spectral characteristics of the baseline audio

Sources: [audiocraft/models/multibanddiffusion.py:182-191]()

### Generation Process

The generation process uses multiple diffusion models, each responsible for a different frequency band:

```mermaid
flowchart TD
    A["Embeddings"] --> B["Initial Noise 1"]
    A --> C["Initial Noise 2"]
    A --> D["Initial Noise N"]
    
    B --> E["DiffusionProcess 1"]
    C --> F["DiffusionProcess 2"]
    D --> G["DiffusionProcess N"]
    
    E --> H["Band 1 Output"]
    F --> I["Band 2 Output"]
    G --> J["Band N Output"]
    
    H --> K["Sum Bands"]
    I --> K
    J --> K
    
    K --> L["Final Audio"]
```

The `generate` method:
1. Takes latent embeddings from the compression model
2. Initializes noise for each band
3. Applies each diffusion process to its corresponding band
4. Combines all band outputs to form the final audio

Sources: [audiocraft/models/multibanddiffusion.py:133-149]()

### Re-equalization

After generating audio with diffusion models, the `re_eq` method matches the spectral characteristics of the diffusion output to the reference audio (typically the EnCodec decoder output). This ensures the enhanced audio maintains appropriate frequency balance:

```python
def re_eq(self, wav: torch.Tensor, ref: torch.Tensor, n_bands: int = 32, strictness: float = 1):
    # Split signals into frequency bands
    # Adjust the amplitude of each band to match reference
    # Combine bands back together
```

Sources: [audiocraft/models/multibanddiffusion.py:151-165]()

## Technical Details

### Loading Diffusion Models

The MultiBand Diffusion system uses the `load_diffusion_models` function from `loaders.py` to load pre-trained models. This function:

1. Loads the checkpoint file
2. Extracts model configurations, states, and sample rate information
3. Initializes multiple diffusion models and their processors
4. Sets up noise schedules for each model

Sources: [audiocraft/models/loaders.py:175-203]()

### DiffusionProcess

Each `DiffusionProcess` instance handles the gradual denoising of a specific frequency band:

```python
def generate(self, condition: torch.Tensor, initial_noise: torch.Tensor,
             step_list: tp.Optional[tp.List[int]] = None):
    """Perform one diffusion process to generate one of the bands."""
    return self.schedule.generate_subsampled(model=self.model, initial=initial_noise, 
                                             step_list=step_list, condition=condition)
```

The process uses:
- A U-Net model (`DiffusionUnet`) to predict noise at each step
- A noise schedule that defines how noise is gradually removed
- The conditioning from the EnCodec embeddings to guide the generation

Sources: [audiocraft/models/multibanddiffusion.py:36-45]()

## Usage in Demo Applications

In the MusicGen demo applications, MultiBand Diffusion is provided as an optional decoder that users can select:

```python
decoder = gr.Radio(["Default", "MultiBand_Diffusion"],
                  label="Decoder", value="Default", interactive=True)
```

When selected, the application will run both the standard EnCodec decoder and the MultiBand Diffusion decoder, allowing users to compare the results:

```python
if USE_DIFFUSION:
    out_diffusion = mbd.tokens_to_wav(output[1])
    display_audio(output[0], sample_rate=32000)  # Standard output
    display_audio(out_diffusion, sample_rate=32000)  # MBD output
```

The demo applications note that MultiBand Diffusion "Should improve the audio quality, at an extra computational cost."

Sources: [demos/musicgen_style_app.py:262-264](), [demos/musicgen_style_app.py:319-324](), [demos/musicgen_style_demo.ipynb:20-26]()

---

# Page: Architecture Components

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

# Page: EnCodec and Compression Models

# EnCodec and Compression Models

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [audiocraft/models/audiogen.py](audiocraft/models/audiogen.py)
- [audiocraft/models/encodec.py](audiocraft/models/encodec.py)
- [audiocraft/models/loaders.py](audiocraft/models/loaders.py)
- [audiocraft/models/multibanddiffusion.py](audiocraft/models/multibanddiffusion.py)
- [audiocraft/modules/codebooks_patterns.py](audiocraft/modules/codebooks_patterns.py)
- [docs/MUSICGEN.md](docs/MUSICGEN.md)
- [tests/models/test_musicgen.py](tests/models/test_musicgen.py)

</details>



EnCodec and Compression Models serve as the foundation for audio tokenization in the AudioCraft framework. This document explains how audio is compressed into discrete tokens that language models can manipulate and how these tokens are converted back to waveforms. For information about the language models that operate on these tokens, see [Language Models](#3.2).

## 1. Compression Model Interface

The core abstraction in the compression model system is the `CompressionModel` abstract class, which defines the interface that all audio compression models must implement.

```mermaid
classDiagram
    class CompressionModel {
        <<ABC>>
        +forward(x: Tensor) QuantizedResult
        +encode(x: Tensor) (Tensor, Tensor)
        +decode(codes: Tensor, scale: Tensor) Tensor
        +decode_latent(codes: Tensor) Tensor
        +channels: int
        +frame_rate: float
        +sample_rate: int
        +cardinality: int
        +num_codebooks: int
        +total_codebooks: int
        +set_num_codebooks(n: int)
        +get_pretrained(name: str, device) CompressionModel
    }
    
    class EncodecModel {
        +encoder: Module
        +decoder: Module
        +quantizer: BaseQuantizer
        +frame_rate: float
        +sample_rate: int
        +channels: int
        +causal: bool
        +renormalize: bool
    }
    
    class DAC {
        +model
        +n_quantizers: int
    }
    
    class HFEncodecCompressionModel {
        +model: HFEncodecModel
        +possible_num_codebooks: List[int]
    }
    
    class InterleaveStereoCompressionModel {
        +model: CompressionModel
        +per_timestep: bool
    }
    
    CompressionModel <|-- EncodecModel
    CompressionModel <|-- DAC
    CompressionModel <|-- HFEncodecCompressionModel
    CompressionModel <|-- InterleaveStereoCompressionModel
```

The `CompressionModel` abstract class defines several key methods and properties:

- **encode**: Converts audio to discrete tokens
- **decode**: Converts tokens back to audio
- **decode_latent**: Converts tokens to continuous latent representations
- **frame_rate**: The rate at which tokens are produced (tokens per second)
- **sample_rate**: The audio sample rate
- **cardinality**: The number of possible values each token can take
- **num_codebooks**: The number of parallel codebooks used for quantization

Sources: [audiocraft/models/encodec.py:28-122](https://github.com/facebookresearch/audiocraft/blob/main/audiocraft/models/encodec.py#L28-L122)

## 2. EnCodec Implementation

EnCodec is implemented in the `EncodecModel` class, which provides a complete audio compression solution.

```mermaid
flowchart LR
    A["Raw Audio\n(B, C, T)"] --> B["EnCodec Encoder"]
    B --> C["Continuous Embeddings"]
    C --> D["Quantizer"]
    D --> E["Discrete Tokens\n(B, K, T')"]
    E --> F["EnCodec Decoder"]
    F --> G["Reconstructed Audio\n(B, C, T)"]
    
    subgraph EncodecModel
        B
        C
        D
        F
    end
    
    style A fill:#f9f9f9,stroke:#333
    style G fill:#f9f9f9,stroke:#333
    style C fill:#f9f9f9,stroke:#333
    style E fill:#f9f9f9,stroke:#333
```

The Encoding/Decoding process:

1. **Preprocessing**: Optionally normalizes audio amplitude
2. **Encoding**: The encoder converts audio waveforms to a continuous latent representation
3. **Quantization**: The quantizer discretizes the continuous representation into tokens from a fixed vocabulary
4. **Decoding**: The decoder converts the quantized representation back to audio

EnCodec uses multiple codebooks in parallel to represent different aspects of the audio signal, allowing for more efficient compression while maintaining audio quality.

Sources: [audiocraft/models/encodec.py:125-259](https://github.com/facebookresearch/audiocraft/blob/main/audiocraft/models/encodec.py#L125-L259)

## 3. Available Compression Models

AudioCraft provides several compression model implementations:

### 3.1 Native EnCodec Model

The `EncodecModel` class is the primary implementation of the compression model interface. It handles encoding audio to tokens and decoding tokens back to audio.

### 3.2 Descript Audio Codec (DAC) Wrapper

The `DAC` class provides a wrapper around the Descript Audio Codec, allowing it to be used within the AudioCraft framework.

### 3.3 HuggingFace EnCodec Integration

The `HFEncodecCompressionModel` class integrates Hugging Face's implementation of EnCodec, making it compatible with AudioCraft.

### 3.4 Stereo Support

The `InterleaveStereoCompressionModel` wraps any mono compression model to support stereo audio by processing left and right channels independently and interleaving their codebooks.

```mermaid
flowchart TD
    A["Stereo Audio\n(B, 2, T)"] --> B["Split Channels"]
    
    B --> C["Left Channel\n(B, 1, T)"]
    B --> D["Right Channel\n(B, 1, T)"]
    
    C --> E["Mono Compression\nModel"]
    D --> F["Mono Compression\nModel"]
    
    E --> G["Left Tokens\n(B, K, T')"]
    F --> H["Right Tokens\n(B, K, T')"]
    
    G --> I["Interleave Codebooks"]
    H --> I
    
    I --> J["Interleaved Tokens\n(B, K*2, T')"]
    
    style A fill:#f9f9f9,stroke:#333
    style J fill:#f9f9f9,stroke:#333
```

The interleaving can be done either on the codebook dimension or the timestep dimension, controlled by the `per_timestep` parameter.

Sources: [audiocraft/models/encodec.py:262-321](https://github.com/facebookresearch/audiocraft/blob/main/audiocraft/models/encodec.py#L262-L321), [audiocraft/models/encodec.py:324-394](https://github.com/facebookresearch/audiocraft/blob/main/audiocraft/models/encodec.py#L324-L394), [audiocraft/models/encodec.py:397-507](https://github.com/facebookresearch/audiocraft/blob/main/audiocraft/models/encodec.py#L397-L507)

## 4. Codebook Patterns and Token Organization

AudioCraft provides sophisticated mechanisms for organizing and manipulating tokens through various codebook patterns.

```mermaid
flowchart TD
    A["CodebooksPatternProvider"] --> B["DelayedPatternProvider"]
    A --> E["UnrolledPatternProvider"]
    A --> F["CoarseFirstPattern"]
    A --> G["MusicLMPattern"]
    B --> C["ParallelPatternProvider"]
```

Codebook patterns determine how multiple codebooks are interleaved in the sequence, which affects how the language model processes them. Different pattern providers include:

- **DelayedPatternProvider**: Introduces delays between codebooks in the sequence
- **ParallelPatternProvider**: Processes all codebooks in parallel
- **UnrolledPatternProvider**: Completely flattens codebooks with optional delays
- **CoarseFirstPattern**: Processes coarse codebooks first, then fine codebooks
- **MusicLMPattern**: Similar to MusicLM's approach to token organization

These patterns are crucial for enabling efficient training and generation with language models, as they determine the context available when predicting each token.

Sources: [audiocraft/modules/codebooks_patterns.py:270-549](https://github.com/facebookresearch/audiocraft/blob/main/audiocraft/modules/codebooks_patterns.py#L270-L549)

## 5. Loading and Using Compression Models

AudioCraft provides convenient functions for loading pretrained compression models.

```mermaid
flowchart LR
    A["CompressionModel.\nget_pretrained()"] --> B{"Model Type?"}
    
    B -->|"dac_*"| C["DAC"]
    B -->|"debug"| D["Debug Model"]
    B -->|"Local Path"| E["load_compression_model()"]
    B -->|"HF Model"| F["HFEncodecCompressionModel"]
    
    E --> G["Build from Config"]
    E --> H["Load State Dict"]
    
    style A fill:#f9f9f9,stroke:#333
    style C fill:#f9f9f9,stroke:#333
    style D fill:#f9f9f9,stroke:#333
    style F fill:#f9f9f9,stroke:#333
```

AudioCraft supports several pretrained models:
- **dac_44khz** and **dac_24khz**: Descript Audio Codec models
- **facebook/encodec_24khz**: EnCodec model at 24kHz
- **facebook/encodec_32khz**: EnCodec model at 32kHz

Example usage in MusicGen:

```python
# Load a pretrained compression model
compression_model = CompressionModel.get_pretrained('facebook/encodec_32khz')

# Set the number of active codebooks
compression_model.set_num_codebooks(4)

# Encode audio to tokens
tokens, scale = compression_model.encode(audio)

# Decode tokens back to audio
audio_out = compression_model.decode(tokens, scale)
```

Sources: [audiocraft/models/loaders.py:74-91](https://github.com/facebookresearch/audiocraft/blob/main/audiocraft/models/loaders.py#L74-L91), [audiocraft/models/encodec.py:87-122](https://github.com/facebookresearch/audiocraft/blob/main/audiocraft/models/encodec.py#L87-L122)

## 6. Integration with Audio Generation Models

Compression models serve as the tokenization layer for all audio generation models in AudioCraft.

```mermaid
flowchart TD
    A["Audio Generation Model"] --> B["Compression Model"]
    A --> C["Language Model"]
    
    B --> D["Tokenization"]
    D --> E["Audio → Tokens"]
    D --> F["Tokens → Audio"]
    
    C --> G["Token Generation"]
    
    style A fill:#f9f9f9,stroke:#333
    style B fill:#f9f9f9,stroke:#333
    style C fill:#f9f9f9,stroke:#333
```

The audio generation pipeline:
1. **Encoding**: Audio is encoded to discrete tokens by the compression model
2. **Token Generation**: New tokens are generated using the language model, conditioned on text/audio prompts
3. **Decoding**: Generated tokens are decoded back to audio using the compression model

Different models use different configurations:
- **MusicGen**: Uses EnCodec with 4 codebooks sampled at 50 Hz
- **AudioGen**: Similar setup for general audio generation
- **MAGNeT**: Uses a non-autoregressive approach with EnCodec tokenization
- **JASCO**: Uses specialized conditioning with EnCodec tokenization

Sources: [docs/MUSICGEN.md:1-20](https://github.com/facebookresearch/audiocraft/blob/main/docs/MUSICGEN.md#L1-L20), [audiocraft/models/audiogen.py:23-62](https://github.com/facebookresearch/audiocraft/blob/main/audiocraft/models/audiogen.py#L23-L62), [tests/models/test_musicgen.py:10-35](https://github.com/facebookresearch/audiocraft/blob/main/tests/models/test_musicgen.py#L10-L35)

## 7. MultiBand Diffusion Enhancement

AudioCraft also provides MultiBand Diffusion, which can enhance the quality of decoded audio from EnCodec.

```mermaid
flowchart LR
    A["Compression Model\nTokens"] --> B["EnCodec Decoder"]
    A --> C["MultiBand Diffusion"]
    
    B --> D["Basic Decoded Audio"]
    C --> E["Enhanced Audio"]
    
    style A fill:#f9f9f9,stroke:#333
    style D fill:#f9f9f9,stroke:#333
    style E fill:#f9f9f9,stroke:#333
```

MultiBand Diffusion operates directly on the latent representations from the compression model to generate higher-quality audio. It provides an alternative decoding path that can produce more natural-sounding results.

Key features:
- Works with any EnCodec or compression model
- Provides multiple diffusion models for different frequency bands
- Includes pretrained models for MusicGen and general audio

Sources: [audiocraft/models/multibanddiffusion.py:25-191](https://github.com/facebookresearch/audiocraft/blob/main/audiocraft/models/multibanddiffusion.py#L25-L191)

## 8. Conclusion

The EnCodec and Compression Models system provides a flexible foundation for audio tokenization in AudioCraft. By converting audio to discrete tokens and back, it enables language models to generate high-quality audio based on various conditioning inputs. The system supports multiple implementations, stereo audio, and advanced token organization patterns, making it a versatile component for audio generation.

---

# Page: Language Models

# Language Models

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [audiocraft/models/lm.py](audiocraft/models/lm.py)
- [audiocraft/models/lm_magnet.py](audiocraft/models/lm_magnet.py)

</details>



## Purpose and Scope

This document provides detailed documentation of the language model architecture used across the AudioCraft models for generating audio tokens. These language models operate on discrete tokens produced by audio compression models (see [EnCodec and Compression Models](#3.1)) and are responsible for the actual generation process in all AudioCraft models.

The language models in AudioCraft primarily serve two approaches:
- Autoregressive generation (used in MusicGen, AudioGen, and JASCO)
- Non-autoregressive generation (used in MAGNeT)

Sources: [audiocraft/models/lm.py:120-322](), [audiocraft/models/lm_magnet.py:26-42]()

## Language Model Architecture

```mermaid
graph TD
    A["LMModel (Base Class)"] --> B["MagnetLMModel (MAGNeT)"]

    subgraph "Core Components"
        C["Embedding Layers"]
        D["Transformer Encoder"]
        E["Output Projection"]
        F["Pattern Provider"]
        G["Conditioning Provider"]
        H["Condition Fuser"]
    end

    A --- C
    A --- D
    A --- E
    A --- F
    A --- G
    A --- H

    subgraph "Generation Mechanisms"
        I["Autoregressive Generation (LMModel)"]
        J["Non-autoregressive Generation (MagnetLMModel)"]
    end

    A --> I
    B --> J

    style A fill:#f5f5f5,stroke:#333
    style B fill:#f5f5f5,stroke:#333
```

The language models in AudioCraft are built around transformer architectures that operate on discrete tokens from an audio compression model. The base `LMModel` class implements the standard autoregressive approach, while `MagnetLMModel` extends it with non-autoregressive capabilities.

Sources: [audiocraft/models/lm.py:120-177](), [audiocraft/models/lm_magnet.py:26-46]()

## Base Language Model

### Architecture Components

The base language model (`LMModel`) consists of the following key components:

```mermaid
flowchart TD
    A["Input Tokens\n[B, K, T]"] --> B["Token Embeddings"]
    B --> C["Fused with Conditions"]
    C --> D["Transformer Encoder"]
    D --> E["Output Norm (Optional)"]
    E --> F["Output Projections"]
    F --> G["Logits\n[B, K, T, card]"]
    
    H["Conditioning\nAttributes"] --> I["ConditioningProvider"]
    I --> J["Condition Tensors"]
    J --> C
    
    K["Pattern Provider"] --> L["Interleaving Pattern"]
    L --> A
    
    style A fill:#f5f5f5,stroke:#333
    style G fill:#f5f5f5,stroke:#333
    style H fill:#f5f5f5,stroke:#333
```

- **Token Embeddings**: The model has separate embedding layers for each codebook stream (`n_q` parallel streams)
- **Transformer Encoder**: A StreamingTransformer that processes the embedded tokens
- **Output Projections**: Linear layers projecting to vocabulary size for each codebook
- **Pattern Provider**: Determines how tokens are interleaved during generation
- **Conditioning System**: Processes text and other conditions to guide generation

Sources: [audiocraft/models/lm.py:142-177](), [audiocraft/models/lm.py:217-267]()

### Core Parameters

| Parameter | Description |
|-----------|-------------|
| `n_q` | Number of codebook streams (parallel quantizers) |
| `card` | Cardinality of the vocabulary for each codebook |
| `dim` | Dimension of the transformer encoder |
| `num_heads` | Number of attention heads |
| `hidden_scale` | Scale for hidden feedforward dimension |
| `cfg_dropout` | Classifier-free guidance dropout probability |
| `cfg_coef` | Classifier-free guidance coefficient |

Sources: [audiocraft/models/lm.py:122-156]()

### Forward Pass and Prediction

The language model's forward pass takes a sequence of tokens and conditions as input:

1. **Input Embedding**: Each codebook stream's tokens are embedded and summed
2. **Condition Processing**: Text and other conditions are processed and tokenized
3. **Fusing**: Conditions are fused with the embedded tokens
4. **Transformer Processing**: The combined input is processed by the transformer encoder
5. **Output Projection**: Transformer outputs are projected to vocabulary logits for each codebook

The output logits are then used to predict the next token during generation.

Sources: [audiocraft/models/lm.py:221-269](), [audiocraft/models/lm.py:270-321]()

## Generation Process

```mermaid
flowchart TD
    A["Input Prompt\n(Optional)"] --> B["Initialize Generation\nSequence"]
    C["Text/Attributes\nConditions"] --> D["Process Conditions"]
    
    B --> E["Iterative Generation Loop"]
    D --> E
    
    E -->|"For each step"| F["Build Pattern Sequence"]
    F --> G["Apply LM Forward Pass"]
    G --> H["Sample Next Token"]
    H --> I["Update Generation Sequence"]
    I --> J{"Finished?"}
    J -->|"No"| F
    J -->|"Yes"| K["Final Generated\nSequence"]
    
    subgraph "Classifier-Free Guidance"
        L["Apply Model with Conditions"]
        M["Apply Model without Conditions"]
        N["cfg_logits = uncond_logits + cfg_coef * (cond_logits - uncond_logits)"]
    end
    
    G --> L
    G --> M
    L --> N
    M --> N
    N --> H
    
    style A fill:#f5f5f5,stroke:#333
    style C fill:#f5f5f5,stroke:#333
    style K fill:#f5f5f5,stroke:#333
```

The generation process in `LMModel` follows these steps:

1. **Initialization**: Start with an optional prompt or empty sequence
2. **Condition Processing**: Process text and other conditioning attributes
3. **Iterative Generation**: 
   - For each step, build a pattern sequence from current tokens
   - Apply model to get logits for next token prediction
   - Sample next token using configurable strategies (greedy, top-k, top-p)
   - Update generation sequence and repeat until completion
4. **Classifier-Free Guidance**: Combine conditional and unconditional outputs to guide generation

Sources: [audiocraft/models/lm.py:420-587](), [audiocraft/models/lm.py:323-418]()

### Sampling Strategies

The model supports multiple sampling strategies:

- **Greedy Sampling**: Always select the highest probability token
- **Temperature Sampling**: Apply temperature to softmax probabilities
- **Top-k Sampling**: Sample from the k most likely tokens
- **Top-p (Nucleus) Sampling**: Sample from tokens that cumulatively exceed probability p

Sources: [audiocraft/models/lm.py:323-418]()

## Classifier-Free Guidance

Classifier-Free Guidance (CFG) is a key technique used in AudioCraft models to enhance adherence to conditioning inputs. The language models implement several CFG mechanisms:

```mermaid
flowchart LR
    A["Input Sequence"] --> B["Duplicate Input"]
    C["Conditions"] --> D["ConditioningProvider"]
    E["Null Conditions"] --> D
    
    B --> F["Model with Conditions"]
    B --> G["Model without Conditions"]
    D --> F
    D --> G
    
    F --> H["Conditional Logits"]
    G --> I["Unconditional Logits"]
    
    H --> J["CFG Interpolation\nuncond + cfg_coef * (cond - uncond)"]
    I --> J
    
    J --> K["Final Logits for Sampling"]
    
    style A fill:#f5f5f5,stroke:#333
    style C fill:#f5f5f5,stroke:#333
    style K fill:#f5f5f5,stroke:#333
```

Three CFG approaches are implemented:

1. **Standard CFG**: Interpolates between conditional and unconditional outputs
   ```
   logits = uncond_logits + cfg_coef * (cond_logits - uncond_logits)
   ```

2. **Two-Step CFG**: Runs the model separately for conditional and unconditional inputs
   - Useful for certain training-inference alignment scenarios
   - Enabled with the `two_step_cfg` parameter

3. **Double CFG** (MusicGen-Style): Uses three separate predictions to balance multiple conditions
   ```
   logits = uncond_logits + cfg_coef * (wav_logits + cfg_coef_beta * (cond_logits - wav_logits) - uncond_logits)
   ```
   - Used when balancing text and style conditions in MusicGen-Style

Sources: [audiocraft/models/lm.py:323-401](), [audiocraft/models/lm.py:442-512]()

## MAGNeT Language Model

The `MagnetLMModel` extends the base `LMModel` with non-autoregressive capabilities for parallel audio token generation.

```mermaid
flowchart TD
    A["MagnetLMModel"] -->|"extends"| B["LMModel"]
    
    subgraph "MAGNeT-Specific Features"
        C["Restricted Attention\nper Codebook Level"]
        D["Span-based Masking"]
        E["Iterative Refinement\nper Codebook"]
        F["Non-autoregressive\nGeneration"]
    end
    
    A --- C
    A --- D
    A --- E
    A --- F
    
    G["CFG with Annealing"] --- A
    H["Span Scoring\nMechanisms"] --- A
    
    style A fill:#f5f5f5,stroke:#333
    style B fill:#f5f5f5,stroke:#333
```

### Key Differences from Base LM

1. **Non-autoregressive generation**: Generates tokens in parallel rather than one at a time
2. **Codebook-by-codebook prediction**: Predicts each codebook level sequentially
3. **Restricted attention**: Different attention patterns for different codebook levels
4. **Span-based masking**: Masks spans of tokens rather than individual tokens
5. **Iterative refinement**: Multiple refinement steps per codebook level

Sources: [audiocraft/models/lm_magnet.py:26-116](), [audiocraft/models/lm_magnet.py:151-262]()

### Generation Process

MAGNeT generation follows these steps:

1. **Initialize**: Start with all tokens masked except optional prompt
2. **For each codebook level** (stage):
   - Run multiple iterative refinement steps
   - Gradually unmask tokens with annealed classifier-free guidance
   - Score spans of tokens for selective remasking
   - Refine predictions with decreasing temperature
3. **Complete generation**: All codebooks predicted in sequence

Sources: [audiocraft/models/lm_magnet.py:152-262](), [audiocraft/models/lm_magnet.py:264-440]()

## Integration with Other Components

```mermaid
flowchart LR
    A["EnCodec / Compression Model"] -->|"Audio Tokens"| B["Language Models"]
    C["ConditioningAttributes"] -->|"Text, Style,\nMelody, etc."| D["ConditioningProvider"]
    D -->|"Condition Tensors"| B
    
    B -->|"Generated Tokens"| E["EnCodec Decoder"]
    E --> F["Generated Audio"]
    
    B -->|"Optional"| G["MultiBand Diffusion"]
    G --> F
    
    style A fill:#f5f5f5,stroke:#333
    style B fill:#f5f5f5,stroke:#333
    style C fill:#f5f5f5,stroke:#333
    style F fill:#f5f5f5,stroke:#333
```

The language models integrate with other AudioCraft components:

1. **EnCodec**: Provides audio tokens as input and decodes generated tokens
2. **Conditioning System**: Processes text, style, melody, and other conditioning inputs
3. **MultiBand Diffusion**: Optional enhancement step for generated tokens

Sources: [audiocraft/models/lm.py:120-177](), [audiocraft/models/lm.py:420-587]()

## Usage in AudioCraft Models

| Model | Language Model Type | Generation Approach | Special Features |
|-------|--------------------|--------------------|-----------------|
| MusicGen | LMModel | Autoregressive | Text-to-music generation |
| AudioGen | LMModel | Autoregressive | Text-to-general-audio generation |
| MAGNeT | MagnetLMModel | Non-autoregressive | Faster generation, parallel decoding |
| JASCO | LMModel | Autoregressive | Multiple specialized conditions (melody, chords, drums) |
| MusicGen-Style | LMModel | Autoregressive | Double CFG for text and style conditions |

Sources: [audiocraft/models/lm.py:120-177](), [audiocraft/models/lm_magnet.py:26-42]()

---

# Page: Streaming Transformer Architecture

# Streaming Transformer Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [audiocraft/modules/transformer.py](audiocraft/modules/transformer.py)
- [tests/modules/test_rope.py](tests/modules/test_rope.py)
- [tests/modules/test_transformer.py](tests/modules/test_transformer.py)

</details>



This document provides detailed information about the streaming transformer architecture implemented in the AudioCraft framework. This architecture enables efficient processing of sequential data with support for incremental evaluation, making it suitable for real-time audio generation. For information about the language models using this architecture, see [Language Models](#3.2).

## Overview

The streaming transformer architecture extends the standard transformer model with capabilities for causal, incremental processing. This allows models to generate content piece by piece without requiring the entire sequence to be processed at once, which is critical for real-time audio generation applications.

```mermaid
flowchart TD
    A["StreamingModule"] --> B["StreamingMultiheadAttention"]
    A --> C["StreamingTransformerLayer"]
    A --> D["StreamingTransformer"]
    C --> E["Layer-specific components"]
    E --> F["Self-attention"]
    E --> G["Cross-attention (optional)"]
    E --> H["Feed Forward Network"]
    D --> I["Multiple transformer layers"]
    I --> C
    J["RotaryEmbedding"] -.-> B
    K["LayerScale"] -.-> C
```

Sources: [audiocraft/modules/transformer.py:8-14](), [audiocraft/modules/transformer.py:577-594]()

## Key Components

### StreamingModule

The foundation of the streaming architecture is the `StreamingModule` base class. All streaming components inherit from this class, which provides methods for:

1. Managing streaming state between consecutive calls
2. Entering and exiting streaming mode
3. Saving and restoring streaming state

This enables models to maintain context information between processing chunks, critical for coherent generation.

Sources: [audiocraft/modules/transformer.py:26]()

### StreamingMultiheadAttention

`StreamingMultiheadAttention` extends the standard PyTorch multihead attention mechanism with streaming capabilities.

```mermaid
classDiagram
    class StreamingMultiheadAttention {
        +embed_dim: int
        +num_heads: int
        +causal: bool
        +past_context: Optional[int]
        +memory_efficient: bool
        +rope: Optional[RotaryEmbedding]
        +cross_attention: bool
        +kv_repeat: int
        +forward(query, key, value)
        -_complete_kv(k, v)
        -_get_mask(current_steps)
        -_apply_rope(query, key)
    }
    StreamingMultiheadAttention --|> StreamingModule
```

Key features include:

- **Causal masking**: Automatic application of causal masks to ensure predictions only depend on previous tokens
- **Limited context window**: Optional finite receptive field through the `past_context` parameter
- **Memory-efficient attention**: Support for xformers-based efficient attention implementation
- **Rotary embeddings**: Optional integration with RoPE (Rotary Position Embeddings)
- **Cross-attention support**: Ability to attend to a different sequence (e.g., for encoder-decoder architectures)
- **Key-value caching**: Storage of past keys and values for efficient incremental generation

Sources: [audiocraft/modules/transformer.py:138-451]()

### StreamingTransformerLayer

This class implements a single transformer encoder layer with streaming capabilities.

```mermaid
flowchart LR
    A["Input x"] --> B["Self-Attention"]
    B --> C["Layer Norm + Residual"]
    C --> D["Cross-Attention (optional)"]
    D --> E["Layer Norm + Residual"]
    E --> F["Feed Forward"]
    F --> G["Layer Norm + Residual"]
    G --> H["Output"]
    
    subgraph "LayerScale (optional)"
        I["Scale residual connections"]
    end
    
    I -.-> C
    I -.-> E
    I -.-> G
```

Key features include:

- **Norm-first architecture**: Option to apply layer normalization before attention and feed-forward blocks
- **Cross-attention**: Optional cross-attention mechanism for encoder-decoder scenarios
- **LayerScale**: Optional scaling of residual connections for improved training stability
- **Positional embeddings**: Support for different positional embedding strategies
- **Query-Key Layer Normalization**: Optional layer normalization applied to queries and keys before attention

Sources: [audiocraft/modules/transformer.py:454-574]()

### StreamingTransformer

The top-level transformer model implementation, composed of multiple `StreamingTransformerLayer` instances.

```mermaid
classDiagram
    class StreamingTransformer {
        +positional_embedding: str
        +layers: ModuleList
        +rope: Optional[RotaryEmbedding]
        +checkpointing: str
        +forward(x)
        -_apply_layer(layer, *args, **kwargs)
        +make_optim_group()
    }
    StreamingTransformer --|> StreamingModule
```

Key features include:

- **Positional embeddings**: Support for sinusoidal ('sin'), rotary ('rope'), or combined ('sin_rope') positional embeddings
- **Finite context**: Optional limitation of context window through the `past_context` parameter
- **Checkpointing**: Multiple strategies for gradient checkpointing to reduce memory usage during training
- **Optimization parameters**: Customizable learning rate and weight decay through the `make_optim_group` API

Sources: [audiocraft/modules/transformer.py:577-721]()

## Positional Embeddings

The architecture supports multiple types of positional embeddings:

1. **Sinusoidal embeddings**: Traditional fixed embeddings where position information is added to token embeddings
2. **Rotary embeddings (RoPE)**: Position-dependent rotation of the query and key vectors in attention
3. **Combined approach**: Both sinusoidal and rotary embeddings applied together

```mermaid
flowchart TD
    A["Position encoding strategies"] --> B["Sinusoidal ('sin')"]
    A --> C["Rotary Position Embedding ('rope')"]
    A --> D["Combined ('sin_rope')"]
    
    B --> E["create_sin_embedding()"]
    C --> F["RotaryEmbedding class"]
    D --> E
    D --> F
    
    F --> G["rotate_qk() method"]
```

The `RotaryEmbedding` class also supports the xPos variant, which applies an exponential decay to the positional embedding, improving extrapolation to unseen sequence lengths.

Sources: [audiocraft/modules/transformer.py:70-89](), [audiocraft/modules/transformer.py:634-637](), [tests/modules/test_rope.py:13-156]()

## Memory Efficiency Features

The architecture incorporates several memory optimization techniques:

### Efficient Attention Implementation

Support for both PyTorch's native efficient attention and xformers:

```mermaid
flowchart LR
    A["Efficient attention"] --> B["PyTorch scaled_dot_product_attention"]
    A --> C["xformers memory_efficient_attention"]
    
    D["set_efficient_attention_backend()"] --> A
```

### Gradient Checkpointing

Multiple checkpointing strategies to reduce memory usage during training:

1. **'none'**: No checkpointing
2. **'torch'**: PyTorch's built-in checkpointing
3. **'xformers_default'**: xformers policy that excludes certain operations from checkpointing
4. **'xformers_mm'**: xformers policy focused on matrix multiplication operations

Sources: [audiocraft/modules/transformer.py:662-691](), [audiocraft/modules/transformer.py:400-416]()

## Streaming Process

The streaming process allows for incremental generation by maintaining state between consecutive forward passes.

```mermaid
sequenceDiagram
    participant App as Application
    participant Trans as StreamingTransformer
    participant State as Streaming State
    
    App->>Trans: Enter streaming mode
    Trans->>State: Initialize empty state
    
    loop For each chunk
        App->>Trans: Process chunk
        Trans->>State: Retrieve prior keys/values
        Trans->>Trans: Process with context
        Trans->>State: Update keys/values
        Trans->>App: Return chunk output
    end
    
    App->>Trans: Exit streaming mode
    Trans->>State: Clear state
```

The streaming state contains:

- **past_keys**: Previously processed key vectors
- **past_values**: Previously processed value vectors
- **offsets**: Position counter for correct positional embeddings

Sources: [audiocraft/modules/transformer.py:272-298](), [tests/modules/test_transformer.py:16-49](), [tests/modules/test_transformer.py:134-161]()

## Cross-Attention Support

The architecture supports cross-attention for scenarios where a sequence needs to attend to a different sequence, such as in encoder-decoder architectures.

```mermaid
flowchart TD
    A["Input sequence"] --> B["Self-attention"]
    C["Cross-attention context"] --> D["Cross-attention"]
    B --> D
    D --> E["Output"]
```

Key characteristics:
- Cannot be used with causal masking
- Cannot be used with rotary embeddings
- Streaming only applies to queries, not keys and values

Sources: [audiocraft/modules/transformer.py:165-168](), [audiocraft/modules/transformer.py:542-548](), [tests/modules/test_transformer.py:164-221]()

## Layer Scaling

The architecture incorporates LayerScale, a technique from [Touvron et al 2021](https://arxiv.org/pdf/2103.17239.pdf) that improves training stability by scaling the residual connections with learnable parameters.

```mermaid
flowchart LR
    A["Residual branch output"] --> B["LayerScale"]
    B --> C["Scaled output"]
    D["learnable scale parameter"] --> B
```

When enabled, LayerScale is applied to the outputs of:
- Self-attention block
- Cross-attention block (if present)
- Feed-forward block

Sources: [audiocraft/modules/transformer.py:112-135](), [audiocraft/modules/transformer.py:516-538]()

## Usage in AudioCraft

Within the AudioCraft framework, the streaming transformer architecture is primarily used for:

1. Language models that generate audio tokens
2. Real-time audio generation applications
3. Models that need causal generation capabilities

```mermaid
flowchart TD
    A["AudioCraft Models"] --> B["MusicGen"]
    A --> C["AudioGen"]
    A --> D["MAGNeT"]
    A --> E["JASCO"]
    
    F["Transformer LM"] --> B
    F --> C
    
    G["MAGNeT LM"] --> D
    
    H["StreamingTransformer"] --> F
    H --> G
    
    I["Streaming Architecture"] --> H
```

The streaming capability is particularly important for deployment scenarios where audio must be generated incrementally rather than all at once.

Sources: [audiocraft/modules/transformer.py:7-14]()

## Performance Considerations

Several features impact the performance and efficiency of the streaming transformer:

| Feature | Impact | Trade-offs |
|---------|--------|------------|
| Memory-efficient attention | Reduced memory usage | Potential small differences in output |
| Attention as float32 | Improved numerical stability | Slightly increased memory usage |
| KV repetition | Faster decoding on tensor core GPUs | Requires dividing number of heads |
| Gradient checkpointing | Reduced memory during training | Increased computation time |
| Limited context window | Reduced memory for long sequences | Potentially reduced model quality |

Sources: [audiocraft/modules/transformer.py:159-170](), [audiocraft/modules/transformer.py:607-622]()

## Testing and Verification

The implementation includes extensive tests to verify:

1. Causal behavior in the attention mechanism
2. Consistency between streaming and batch evaluation
3. Compatibility with PyTorch's native transformer implementation
4. Proper functioning of memory-efficient variants
5. Correct implementation of cross-attention
6. Proper handling of rotary embeddings in streaming mode

These tests ensure that the streaming transformer functions correctly in both batch and incremental generation scenarios.

Sources: [tests/modules/test_transformer.py:16-50](), [tests/modules/test_transformer.py:52-69](), [tests/modules/test_rope.py:66-121]()

---

# Page: Conditioning Systems

# Conditioning Systems

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [audiocraft/models/musicgen.py](audiocraft/models/musicgen.py)
- [audiocraft/modules/conditioners.py](audiocraft/modules/conditioners.py)

</details>



## Purpose and Scope

This document describes the conditioning systems in the AudioCraft framework, which enable controlled audio generation based on various input types such as text descriptions, audio examples, melodies, and symbolic music information. The conditioning system transforms these diverse inputs into a format that can be effectively used by the language models to influence the generation process.

For information about the language models themselves, see [Language Models](#3.2). For specific information about specialized conditioning methods like text prompting or style conditioning, see [Text Conditioning](#4.1) and [Style Conditioning](#4.2).

## Conditioning Architecture Overview

```mermaid
graph TD
    I["Inputs"] --> CA["ConditioningAttributes"]
    CA --> CP["ConditioningProvider"]
    
    subgraph "Conditioner Types"
        T["TextConditioners"] 
        W["WaveformConditioners"]
        J["JointEmbeddingConditioners"]
        S["SymbolicConditioners"]
    end
    
    CP --> T
    CP --> W
    CP --> J
    CP --> S
    
    T --> E["Embeddings"]
    W --> E
    J --> E
    S --> E
    
    E --> CF["ConditionFuser"]
    
    CF --> LM["Language Model Input"]
    
    style CA fill:#fff,stroke:#000
    style CP fill:#fff,stroke:#000
    style CF fill:#fff,stroke:#000
```

The conditioning system consists of several key components:

1. **ConditioningAttributes**: A data structure that holds different types of conditions (text, audio, joint embedding, symbolic)
2. **ConditioningProvider**: Manages different conditioners and prepares the conditions for the model
3. **Conditioners**: Transform specific input types into embeddings that can influence the model
4. **ConditionFuser**: Combines different conditioned embeddings with the model input through various fusion methods

Sources: [audiocraft/modules/conditioners.py:77-126](), [audiocraft/modules/conditioners.py:1469-1668]()

## Data Structures

### ConditioningAttributes

The core data structure in the conditioning system is `ConditioningAttributes`, which organizes different types of conditioning inputs:

```mermaid
classDiagram
    class ConditioningAttributes {
        +Dict[str, Optional[str]] text
        +Dict[str, WavCondition] wav
        +Dict[str, JointEmbedCondition] joint_embed
        +Dict[str, SymbolicCondition] symbolic
        +text_attributes()
        +wav_attributes()
        +joint_embed_attributes()
        +symbolic_attributes()
        +to_flat_dict()
        +from_flat_dict()
    }
    
    class WavCondition {
        +Tensor wav
        +Tensor length
        +List[int] sample_rate
        +List[Optional[str]] path
        +List[Optional[float]] seek_time
    }
    
    class JointEmbedCondition {
        +Tensor wav
        +List[Optional[str]] text
        +Tensor length
        +List[int] sample_rate
        +List[Optional[str]] path
        +List[Optional[float]] seek_time
    }
    
    class SymbolicCondition {
        +Optional[Tensor] frame_chords
        +Optional[Tensor] melody
    }
    
    ConditioningAttributes --> WavCondition
    ConditioningAttributes --> JointEmbedCondition
    ConditioningAttributes --> SymbolicCondition
```

This structure organizes conditions into four categories:
- **text**: Text-based conditions like descriptions or genres
- **wav**: Audio waveform conditions like melodies or reference audio
- **joint_embed**: Combined text and audio conditions
- **symbolic**: Music notation like chords and melody

Sources: [audiocraft/modules/conditioners.py:77-126]()

## Conditioner Hierarchy

```mermaid
graph TD
    BC["BaseConditioner"] --> TC["TextConditioner"]
    BC --> WC["WaveformConditioner"]
    BC --> JEC["JointEmbeddingConditioner"]
    
    TC --> LUT["LUTConditioner"]
    TC --> T5["T5Conditioner"]
    
    WC --> CSC["ChromaStemConditioner"]
    WC --> FE["FeatureExtractor"]
    
    FE --> SC["StyleConditioner"]
    
    JEC --> CLAP["CLAPEmbeddingConditioner"]
    
    style BC fill:#fff,stroke:#000
    style TC fill:#fff,stroke:#000
    style WC fill:#fff,stroke:#000
    style JEC fill:#fff,stroke:#000
```

AudioCraft implements several types of conditioners, each specialized for different input types:

### Text Conditioners
- **LUTConditioner**: Uses lookup tables for simple text conditioning (genres, artists)
- **T5Conditioner**: Uses T5 transformer model for complex text description conditioning

### Waveform Conditioners
- **ChromaStemConditioner**: Extracts chroma features from audio stems for melody conditioning
- **FeatureExtractor**: Base class for extracting features from audio
- **StyleConditioner**: Conditions on audio style by extracting and quantizing features

### Joint Embedding Conditioners
- **CLAPEmbeddingConditioner**: Uses CLAP (Contrastive Language-Audio Pretraining) to create embeddings from either text or audio

Sources: [audiocraft/modules/conditioners.py:345-381](), [audiocraft/modules/conditioners.py:383-515](), [audiocraft/modules/conditioners.py:518-1003](), [audiocraft/modules/conditioners.py:1006-1133]()

## Conditioning Provider and Fusion

```mermaid
flowchart LR
    A["Inputs"] --> B["ConditioningAttributes"]
    B --> C["ConditioningProvider.tokenize()"]
    C --> D["Tokenized Representations"]
    D --> E["ConditioningProvider.forward()"]
    E --> F["(Embeddings, Masks)"]
    F --> G["ConditionFuser"]
    
    G --> H["sum"]
    G --> I["prepend"]
    G --> J["cross"]
    G --> K["input_interpolate"]
    
    H --> L["Model Input"]
    I --> L
    J --> L
    K --> L
    
    style B fill:#fff,stroke:#000
    style C fill:#fff,stroke:#000
    style E fill:#fff,stroke:#000
    style G fill:#fff,stroke:#000
```

The ConditioningProvider and ConditionFuser work together to process and integrate conditions:

1. **ConditioningProvider** ([audiocraft/modules/conditioners.py:1469-1668]()):
   - Manages all conditioners in the system
   - Handles tokenization of inputs in preparation for conditioning
   - Produces embeddings and masks for each condition

2. **ConditionFuser** ([audiocraft/modules/conditioners.py:1672-1764]()):
   - Combines conditions with model input through various fusion methods:
     - **sum**: Adds condition embedding to input embedding
     - **prepend**: Prepends condition tokens to input sequence
     - **cross**: Provides condition for cross-attention
     - **input_interpolate**: Interpolates condition to match input sequence length
     - **ignore**: Skips the condition

Sources: [audiocraft/modules/conditioners.py:1469-1668](), [audiocraft/modules/conditioners.py:1672-1764]()

## Dropout Mechanisms

Dropout mechanisms are essential for enabling classifier-free guidance during inference.

```mermaid
flowchart TD
    A["ConditioningAttributes"] --> B{"Dropout Applied?"}
    B -->|"No"| C["Original Condition"]
    B -->|"Yes"| D["nullify_condition()"]
    
    subgraph "Dropout Types"
        E["AttributeDropout<br>(selective dropout)"]
        F["ClassifierFreeGuidanceDropout<br>(all-or-nothing)"]
    end
    
    E --> B
    F --> B
    
    D --> G["Nullified Condition"]
    C --> H["Language Model"]
    G --> H
    
    style A fill:#fff,stroke:#000
    style B fill:#fff,stroke:#000
    style E fill:#fff,stroke:#000
    style F fill:#fff,stroke:#000
```

The system implements two main dropout mechanisms:

1. **AttributeDropout** ([audiocraft/modules/conditioners.py:1372-1425]()):
   - Selectively drops specific attributes with individual probabilities
   - Allows for fine-grained control over which conditions influence generation

2. **ClassifierFreeGuidanceDropout** ([audiocraft/modules/conditioners.py:1427-1467]()):
   - Drops all conditions with a single probability
   - Used for classifier-free guidance during training

Both dropout mechanisms use helper functions to nullify conditions:
- `nullify_condition()`: Creates a zero tensor for general conditions
- `nullify_wav()`: Nullifies audio wave conditions
- `nullify_joint_embed()`: Nullifies joint embedding conditions
- `nullify_chords()` and `nullify_melody()`: Nullify symbolic music conditions

Sources: [audiocraft/modules/conditioners.py:138-221](), [audiocraft/modules/conditioners.py:1372-1425](), [audiocraft/modules/conditioners.py:1427-1467]()

## Conditioning Workflow

The typical workflow for using the conditioning system involves:

1. **Creating ConditioningAttributes** with the desired inputs:
```python
attributes = ConditioningAttributes(
    text={'description': 'A rock song with electric guitar'},
    wav={'self_wav': melody_wav_condition},
    symbolic={'chords': chord_condition}
)
```

2. **Tokenizing** the inputs using the ConditioningProvider:
```python
tokenized = conditioning_provider.tokenize([attributes])
```

3. **Generating embeddings** from the tokenized inputs:
```python
embeddings = conditioning_provider.forward(tokenized)
```

4. **Fusing** the embeddings with the model input:
```python
model_input, cross_attention_input = condition_fuser(input_tensor, embeddings)
```

Sources: [audiocraft/models/musicgen.py:193-249]()

## Use in Different Models

The conditioning system is used by all AudioCraft models but with different configurations:

| Model | Key Conditioners | Conditioning Types |
|-------|------------------|-------------------|
| MusicGen | T5Conditioner, ChromaStemConditioner | Text, melody |
| MusicGen-Style | T5Conditioner, StyleConditioner | Text, audio style |
| MAGNeT | T5Conditioner | Text |
| JASCO | T5Conditioner, ChromaStemConditioner | Text, melody, chords, drums |

For the MusicGen model, the conditioning flow is:

```mermaid
sequenceDiagram
    participant U as User
    participant MG as MusicGen
    participant CP as ConditioningProvider
    participant LM as Language Model
    
    U->>MG: descriptions, melody_wavs
    MG->>MG: _prepare_tokens_and_attributes()
    MG->>CP: tokenize(attributes)
    CP->>CP: Process text with T5Conditioner
    CP->>CP: Process melody with ChromaStemConditioner
    CP-->>MG: tokenized conditions
    MG->>LM: generate(prompt_tokens, attributes)
    LM->>CP: forward(tokenized)
    CP-->>LM: condition embeddings
    LM->>LM: Generate tokens with conditioning
    LM-->>MG: generated tokens
    MG-->>U: Generated audio
```

Sources: [audiocraft/models/musicgen.py:193-249](), [audiocraft/models/musicgen.py:40-93]()

## Style Conditioning

The StyleConditioner is a specialized waveform conditioner that implements audio conditioning from the paper "Audio Conditioning for Music Generation via Discrete Bottleneck Features":

```mermaid
flowchart TD
    A["Audio Input"] --> B["FeatureExtractor"]
    B --> C["Feature Embeddings"]
    C --> D["Transformer Encoder"]
    D --> E["Transformed Embeddings"]
    E --> F["Residual Vector Quantizer"]
    F --> G["Quantized Embeddings"]
    G --> H["Downsampled Embeddings"]
    H --> I["StyleConditioner Output"]
    
    style A fill:#fff,stroke:#000
    style B fill:#fff,stroke:#000
    style F fill:#fff,stroke:#000
    style I fill:#fff,stroke:#000
```

Parameters that control the style conditioning:
- `eval_q`: Number of quantization streams used at evaluation time
- `excerpt_length`: Length of audio excerpt used for conditioning
- `ds_factor`: Downsampling factor for conditioning
- `encodec_n_q`: Number of EnCodec quantization streams

Sources: [audiocraft/modules/conditioners.py:872-1003](), [audiocraft/models/musicgen.py:134-153]()

## JASCO Conditioning

The JASCO model uses specialized symbolic conditioning for music generation:

```mermaid
graph TD
    A["JASCO Model"] --> B["Text Conditioning"]
    A --> C["Melody Conditioning"]
    A --> D["Chord Conditioning"]
    A --> E["Drum Conditioning"]
    
    C --> F["ChromaStemConditioner"]
    D --> G["ChordsEmbConditioner"]
    E --> H["DrumsConditioner"]
    
    subgraph "SymbolicCondition"
        I["frame_chords"]
        J["melody"]
    end
    
    G --> I
    F --> J
    
    style A fill:#fff,stroke:#000
    style F fill:#fff,stroke:#000
    style G fill:#fff,stroke:#000
    style H fill:#fff,stroke:#000
```

The specialized symbolic conditioners in JASCO allow for fine-grained control over music generation by conditioning on chord progressions, melody, and drum patterns.

Sources: [audiocraft/modules/conditioners.py:46-53](), [audiocraft/modules/conditioners.py:72-75](), [audiocraft/modules/conditioners.py:201-220]()

## Conclusion

The conditioning system in AudioCraft provides a flexible framework for controlling audio generation through various input types. By transforming text descriptions, audio examples, and symbolic music information into embeddings, it enables the language model to generate audio that follows the specified conditions.

The architecture's modularity allows for easy extension with new conditioner types and fusion methods, making it adaptable to different audio generation tasks and models.

---

# Page: Text Conditioning

# Text Conditioning

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [audiocraft/models/musicgen.py](audiocraft/models/musicgen.py)
- [audiocraft/modules/conditioners.py](audiocraft/modules/conditioners.py)

</details>



This page documents the text conditioning system in AudioCraft, which enables models to generate audio based on textual descriptions. Text conditioning is a core feature that allows models like MusicGen to create music from natural language prompts. For information about other conditioning types such as audio-based conditioning, see [Style Conditioning](#4.2), and for music-specific conditioning like chords and melody, see [JASCO Conditioning](#4.3).

## Overview

Text conditioning transforms natural language input (like "an upbeat jazz song with piano") into embeddings that guide the audio generation process. AudioCraft implements two main approaches for text conditioning:

1. **T5-based conditioning** - Uses pre-trained T5 transformer models to create rich text embeddings
2. **Lookup Table (LUT) conditioning** - A simpler approach using word-level embeddings from a lookup table

```mermaid
flowchart LR
    A["Text Input"] --> B["Text Conditioner"]
    B --> C["Text Embeddings"]
    C --> D["Condition Fuser"]
    D --> E["Language Model"]
    E --> F["Generated Tokens"]
    
    subgraph "Text Conditioning"
        B
        C
    end
```

Sources: [audiocraft/modules/conditioners.py:383-515](), [audiocraft/models/musicgen.py:194-211]()

## Conditioning Architecture

Text conditioning in AudioCraft follows a hierarchical architecture with specialized components for different types of text encoding:

```mermaid
classDiagram
    class BaseConditioner {
        +dim: int
        +output_dim: int
        +tokenize()
        +forward()
    }
    
    class TextConditioner {
    }
    
    class T5Conditioner {
        +name: str
        +finetune: bool
        +word_dropout: float
        +normalize_text: bool
        +t5: T5EncoderModel
        +t5_tokenizer: T5Tokenizer
    }
    
    class LUTConditioner {
        +n_bins: int
        +embed: Embedding
        +tokenizer: Tokenizer
    }
    
    class Tokenizer {
        +__call__()
    }
    
    class WhiteSpaceTokenizer {
        +n_bins: int
        +lemma: bool
        +stopwords: bool
        +nlp: SpacyModel
    }
    
    class NoopTokenizer {
        +n_bins: int
    }
    
    BaseConditioner <|-- TextConditioner
    TextConditioner <|-- T5Conditioner
    TextConditioner <|-- LUTConditioner
    Tokenizer <|-- WhiteSpaceTokenizer
    Tokenizer <|-- NoopTokenizer
    LUTConditioner --> Tokenizer
```

This architecture allows for flexible text processing with different levels of complexity. The base `TextConditioner` defines the interface, while specific implementations handle the actual text embedding.

Sources: [audiocraft/modules/conditioners.py:345-381](), [audiocraft/modules/conditioners.py:383-515](), [audiocraft/modules/conditioners.py:239-342]()

## Tokenizers

Tokenizers are responsible for converting text input into token representations that can be processed by conditioners:

### WhiteSpaceTokenizer

This tokenizer is designed for natural language processing of descriptions:

- Splits text by whitespace
- Removes punctuation and stopwords (optional)
- Performs lemmatization (optional) 
- Converts numbers to word form
- Maps words to indices using a hash function

### NoopTokenizer

A simpler tokenizer for global attributes like genre or artist:

- Doesn't split input text
- Treats the entire string as a single token
- Maps the entire string to an index using a hash function

```mermaid
flowchart TD
    A["Text Input"] --> B{"Tokenizer Type"}
    B -- "WhiteSpaceTokenizer" --> C["Split by Words"]
    B -- "NoopTokenizer" --> D["Single Token"]
    
    C --> E["Pre-processing"]
    E --> F["Number to Words"]
    F --> G["Remove Stopwords"]
    G --> H["Lemmatization"]
    
    H --> I["Hash to Indices"]
    D --> I
    
    I --> J["Token Indices + Mask"]
```

Sources: [audiocraft/modules/conditioners.py:239-342]()

## T5Conditioner

The `T5Conditioner` is the more sophisticated text conditioning approach in AudioCraft, using pre-trained T5 transformer models to create rich text embeddings:

### Key Features

- Supports multiple T5 model variants (small, base, large, etc.)
- Optional fine-tuning capabilities
- Word dropout for regularization
- Text normalization option
- Autocast for mixed precision

### Implementation Details

The `T5Conditioner` process involves:

1. **Tokenization**: Convert text to T5 tokens with padding
2. **Embedding**: Pass tokens through T5 encoder to get embeddings
3. **Projection**: Map embeddings to the required output dimension

```mermaid
flowchart LR
    A["Text Input"] --> B["T5 Tokenizer"]
    B --> C["T5 Encoder Model"]
    C --> D["Embedding Projection"]
    D --> E["Output Embedding"]
    
    subgraph "T5Conditioner"
        B
        C
        D
    end
```

Sources: [audiocraft/modules/conditioners.py:422-515]()

## LUTConditioner

The `LUTConditioner` provides a simpler, more lightweight approach to text conditioning using lookup tables:

### Key Features

- Uses hash-based lookup rather than deep language models
- Choice of tokenization strategy (WhiteSpaceTokenizer or NoopTokenizer)
- Lower computational cost compared to T5

### Implementation Details

The LUTConditioner process involves:

1. **Tokenization**: Convert text to token indices using the selected tokenizer
2. **Embedding**: Look up embeddings for each token in an embedding table
3. **Projection**: Map embeddings to required output dimension

```mermaid
flowchart LR
    A["Text Input"] --> B["Tokenizer"]
    B --> C["Token Indices"]
    C --> D["Embedding Lookup"]
    D --> E["Projection"]
    E --> F["Output Embedding"]
    
    subgraph "LUTConditioner"
        B
        C
        D
        E
    end
```

Sources: [audiocraft/modules/conditioners.py:387-419]()

## Integration with ConditioningProvider

The `ConditioningProvider` manages all conditioners, including text conditioners, and coordinates the conditioning process:

```mermaid
flowchart TD
    A["ConditioningAttributes"] --> B["ConditioningProvider"]
    
    B --> C["T5Conditioner"]
    B --> D["LUTConditioner"]
    B --> E["Other Conditioners"]
    
    C --> F["ConditionFuser"]
    D --> F
    E --> F
    
    F --> G["Language Model Input"]
```

The conditioning process follows these steps:

1. Text inputs are stored in `ConditioningAttributes` objects
2. `ConditioningProvider.tokenize()` preprocesses inputs through appropriate conditioners
3. `ConditioningProvider.forward()` generates embeddings from tokenized representations
4. `ConditionFuser` combines all conditionings into the format expected by the language model

Sources: [audiocraft/modules/conditioners.py:1469-1670](), [audiocraft/modules/conditioners.py:1672-1763]()

## Text Conditioning in MusicGen

MusicGen uses text conditioning to generate music from descriptions. Here's how text conditioning integrates into MusicGen's generation process:

```mermaid
flowchart TD
    A["Text Descriptions"] --> B["ConditioningAttributes"]
    B --> C["ConditioningProvider"]
    C --> D["LM Generate"]
    D --> E["Audio Tokens"]
    E --> F["Audio Decoder"]
    F --> G["Generated Audio"]
    
    H["Other Conditions"] --> B
```

The implementation in the MusicGen model shows:

1. `_prepare_tokens_and_attributes()` converts text descriptions to conditioning attributes
2. These attributes are passed to the language model during token generation
3. Generated tokens are then decoded to audio by the compression model

Sources: [audiocraft/models/musicgen.py:194-211](), [audiocraft/models/musicgen.py:251-338]()

## Classifier-Free Guidance

Text conditioning in AudioCraft supports classifier-free guidance (CFG), which is a technique to improve generation quality by occasionally dropping text conditions during training:

```mermaid
flowchart TD
    A["Conditioning Attributes"] --> B{"Random Dropout?"}
    B -- "Yes" --> C["Nullify Text Condition"]
    B -- "No" --> D["Keep Text Condition"]
    
    C --> E["LM Generation"]
    D --> E
    
    subgraph "ClassifierFreeGuidanceDropout"
        B
        C
    end
```

During inference, the model can combine:
- Unconditional generation (with nullified text)
- Conditional generation (with text)

This process is controlled by the `cfg_coef` parameter, which determines how much to weight the conditional versus unconditional outputs.

Sources: [audiocraft/modules/conditioners.py:1427-1467](), [audiocraft/models/musicgen.py:96-132]()

## Usage Example

Here's how text conditioning is used in a typical generation workflow:

```python
# Create a MusicGen model
model = MusicGen.get_pretrained()

# Set generation parameters, including cfg_coef for classifier-free guidance
model.set_generation_params(
    use_sampling=True,
    top_k=250,
    top_p=0.0,
    temperature=1.0,
    cfg_coef=3.0  # Controls strength of text conditioning
)

# Generate audio from text descriptions
descriptions = ["An electronic dance track with a driving beat and synthesizers"]
audio = model.generate(descriptions)
```

The provided text description is processed by the text conditioner and guides the generation process through the language model.

Sources: [audiocraft/models/musicgen.py:40-95](), [audiocraft/models/musicgen.py:96-132]()

## Summary

Text conditioning in AudioCraft provides a flexible system for guiding audio generation using natural language descriptions. The system offers:

1. Choice between deep transformer-based conditioning (T5) and lightweight lookup-based conditioning (LUT)
2. Integration with other conditioning types through the ConditioningProvider
3. Support for classifier-free guidance to improve generation quality
4. Flexible tokenization strategies for different text input types

This system enables models like MusicGen to generate high-quality audio that matches text descriptions, a key capability of AudioCraft's audio generation pipeline.

---

# Page: Style Conditioning

# Style Conditioning

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [config/conditioner/style2music.yaml](config/conditioner/style2music.yaml)
- [docs/MUSICGEN_STYLE.md](docs/MUSICGEN_STYLE.md)
- [model_cards/MUSICGEN_STYLE_MODEL_CARD.md](model_cards/MUSICGEN_STYLE_MODEL_CARD.md)

</details>



## Purpose and Overview
Style Conditioning is a feature in AudioCraft that enables MusicGen-Style to generate music that mimics the stylistic characteristics of a provided audio example. It works by extracting meaningful features from a short audio excerpt (between 1.5 and 4.5 seconds) and using these features to guide the music generation process.

Style Conditioning can be used alone for pure style-to-music generation or combined with text conditioning for text-and-style-to-music generation. For information about text-only conditioning, see [Text Conditioning](#4.1).

Sources: [docs/MUSICGEN_STYLE.md:5-7]()

## Architecture and Components
Style Conditioning is implemented as a conditioner within AudioCraft's conditioning system. It takes audio input, processes it using a MERT (Multimodal Encoder Representations from Transformers) feature extractor, and produces style embeddings that are used to condition the language model during token generation.

Style Conditioning Architecture
```mermaid
graph TD
    A["AudioInput"] --> B["MERTFeatureExtractor"]
    B --> C["FeatureProcessing"]
    C --> D["Quantization(n_q_out=6)"]
    D --> E["StyleEmbeddings"]
    E --> F["ConditioningForLM"]
```

Style Conditioner in Conditioning System
```mermaid
graph TD
    A["ConditioningProvider"] --> B["conditioners.self_wav"]
    A --> C["conditioners.description"]
    
    B --> E["model:style"]
    E --> G["style.model_name:mert"]
    E --> H["style.transformer_scale:default"]
    E --> I["style.encodec_n_q:3"]
    E --> J["style.n_q_out:6"]
    E --> K["style.eval_q:3"]
    
    C --> L["model:t5"]
    
    M["fuser"] --> N["prepend:[self_wav,description]"]
    
    B --> M
    C --> M
    
    M --> O["LanguageModel"]
```

Sources: [docs/MUSICGEN_STYLE.md:5-7](), [config/conditioner/style2music.yaml:24-44]()

## Configuration
Style Conditioning is configured through the `style2music.yaml` configuration file. Key parameters include:

| Parameter | Value | Description |
|-----------|-------|-------------|
| `model_name` | mert | The feature extractor model |
| `encodec_n_q` | 3 | Number of EnCodec quantizers |
| `length` | 3.0 | Default length of audio excerpt (seconds) |
| `ds_factor` | 15 | Downsampling factor (MERT is 75Hz, 75/15 gives 5Hz representations) |
| `n_q_out` | 6 | Number of output quantizers |
| `eval_q` | 3 | Level of quantization for evaluation |
| `varying_lengths` | [1.5, 4.5] | Range of allowed audio excerpt lengths (seconds) |
| `bins` | 1024 | Number of quantization bins |
| `q_dropout` | true | Whether to use quantization dropout during training |
| `batch_norm` | true | Whether to use batch normalization |

Sources: [config/conditioner/style2music.yaml:24-44]()

## Usage
To use Style Conditioning with MusicGen-Style:

1. Load a pretrained MusicGen-Style model using `MusicGen.get_pretrained('facebook/musicgen-style')`
2. Set generation parameters with `model.set_generation_params()`, including `cfg_coef` and optionally `cfg_coef_beta`
3. Set style conditioner parameters with `model.set_style_conditioner_params()`, including `eval_q` and `excerpt_length`
4. Load an audio excerpt for style conditioning
5. Generate new music using `model.generate_with_chroma()`

Style-to-Music Generation Flow
```mermaid
sequenceDiagram
    participant User
    participant MusicGen as "MusicGen.get_pretrained()"
    participant StyleCond as "StyleConditioner"
    participant LM as "LanguageModel"
    participant Decoder as "EnCodecDecoder"
    
    User->>MusicGen: Load model
    User->>MusicGen: set_generation_params(cfg_coef=3.0)
    User->>MusicGen: set_style_conditioner_params(eval_q=1)
    User->>MusicGen: generate_with_chroma(audio_input)
    MusicGen->>StyleCond: Process audio input
    StyleCond->>LM: Provide style embeddings
    LM->>Decoder: Generate tokens
    Decoder->>User: Return generated audio
```

Sources: [docs/MUSICGEN_STYLE.md:66-99]()

Here's an example of style-to-music generation:

```python
model = MusicGen.get_pretrained('facebook/musicgen-style')

model.set_generation_params(
    duration=8,  # generate 8 seconds, can go up to 30
    use_sampling=True, 
    top_k=250,
    cfg_coef=3.,  # Classifier Free Guidance coefficient 
    cfg_coef_beta=None,  # double CFG is only useful for text-and-style conditioning
)

model.set_style_conditioner_params(
    eval_q=1,  # integer between 1 and 6
              # eval_q is the level of quantization that passes
              # through the conditioner. When low, the models adheres less to the 
              # audio conditioning
    excerpt_length=3.,  # the length in seconds that is taken by the model in the provided excerpt
)

melody, sr = torchaudio.load('./assets/electronic.mp3')
wav = model.generate_with_chroma(descriptions=[None, None, None], 
            melody[None].expand(3, -1, -1), sr)  # generates 3 samples
```

Sources: [docs/MUSICGEN_STYLE.md:66-99]()

## Style-and-Text-to-Music Generation

Style Conditioning can be combined with text conditioning to create music that follows both stylistic and descriptive guidance:

```python
model = MusicGen.get_pretrained('facebook/musicgen-style')

model.set_generation_params(
    duration=8,
    use_sampling=True, 
    top_k=250,
    cfg_coef=3.,  # Classifier Free Guidance coefficient 
    cfg_coef_beta=5.,  # double CFG is necessary for text-and-style conditioning
                   # Beta in the double CFG formula. between 1 and 9. When set to 1 it is equivalent to normal CFG. 
                   # When we increase this parameter, the text condition is pushed.
)

model.set_style_conditioner_params(
    eval_q=1,
    excerpt_length=3.,  # between 1.5 and 4.5 seconds but must be shorter than the provided conditioning
)

melody, sr = torchaudio.load('./assets/electronic.mp3')
descriptions = ["8-bit old video game music", "Chill lofi remix", "80s New wave with synthesizer"]
wav = model.generate_with_chroma(descriptions=descriptions, 
            melody[None].expand(3, -1, -1), sr)  # generates 3 samples
```

Sources: [docs/MUSICGEN_STYLE.md:102-140]()

## Integration with AudioCraft
Style Conditioning integrates with the broader AudioCraft framework through the conditioning system. It works alongside text conditioning (via the T5 conditioner) to enable combined text-and-style-based music generation.

MusicGen-Style Generation Pipeline
```mermaid
graph LR
    A["TextInput"] --> B["conditioners.description(t5)"]
    C["AudioInput"] --> D["conditioners.self_wav(style)"]
    B --> E["fuser.prepend"]
    D --> E
    E --> F["LanguageModel"]
    F --> G["GeneratedTokens"]
    G --> H["EnCodecDecoder"]
    H --> I["GeneratedAudio"]
```

Sources: [docs/MUSICGEN_STYLE.md:5-7](), [config/conditioner/style2music.yaml:15-22]()

## Parameter Control and Effects
During inference, you can control various aspects of Style Conditioning:

| Parameter | Range | Effect |
|-----------|-------|--------|
| `eval_q` | 1-6 | Controls the level of quantization. Lower values make the model adhere less to the audio conditioning. |
| `excerpt_length` | 1.5-4.5 | The length in seconds taken from the provided audio excerpt. |
| `cfg_coef` | Typically 3.0 | Classifier Free Guidance coefficient, controls the overall conditioning strength. |
| `cfg_coef_beta` | 1-9 | Controls the balance between text and style conditioning. Higher values push the text condition more. When set to 1, it is equivalent to normal CFG. |

Sources: [docs/MUSICGEN_STYLE.md:83-89](), [docs/MUSICGEN_STYLE.md:114-119]()

## Training Configuration
Style Conditioning for MusicGen-Style is trained using the MusicGenSolver. The configuration for training is provided in the `musicgen_style_32khz.yaml` file, and the conditioner configuration is in `style2music.yaml`.

Dataset configuration for training includes:
- `merge_text_p`: 0.25 (probability of merging text)
- `drop_desc_p`: 0.5 (probability of dropping description)
- `drop_other_p`: 0.5 (probability of dropping other conditioning)

Style Conditioning Training Configuration
```mermaid
graph TD
    A["MusicGenSolver"] --> B["style2music.yaml"]
    B --> C["self_wav.model:style"]
    C --> D["style.model_name:mert"]
    C --> E["style.encodec_n_q:3"]
    C --> F["style.length:3.0"]
    C --> G["style.n_q_out:6"]
    C --> H["style.eval_q:3"]
    
    B --> I["dataset.train"]
    I --> J["merge_text_p:0.25"]
    I --> K["drop_desc_p:0.5"]
    I --> L["drop_other_p:0.5"]
    
    B --> M["classifier_free_guidance"]
    M --> N["training_dropout:0.1"]
    M --> O["inference_coef:3.0"]
    
    B --> P["fuser"]
    P --> Q["prepend:[self_wav,description]"]
```

Sources: [docs/MUSICGEN_STYLE.md:143-146](), [docs/MUSICGEN_STYLE.md:154-156](), [config/conditioner/style2music.yaml:3-22](), [config/conditioner/style2music.yaml:54-59]()

---

# Page: JASCO Conditioning

# JASCO Conditioning

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/actions/audiocraft_build/action.yml](.github/actions/audiocraft_build/action.yml)
- [audiocraft/modules/jasco_conditioners.py](audiocraft/modules/jasco_conditioners.py)
- [demos/jasco_demo.ipynb](demos/jasco_demo.ipynb)
- [docs/JASCO.md](docs/JASCO.md)
- [jasco_demo.ipynb](jasco_demo.ipynb)
- [setup.py](setup.py)

</details>



This document details the specialized conditioning system for the JASCO (Joint Audio and Symbolic Conditioning) model in AudioCraft. The JASCO conditioning system enables fine-grained, temporal control over music generation by incorporating various conditioning signals, including chord progressions, melody contours, and drum patterns. For information about the JASCO model itself, see [JASCO](#2.4). For general information about conditioning systems in AudioCraft, see [Conditioning Systems](#4).

## Overview of JASCO Conditioning

JASCO conditioning extends the standard AudioCraft conditioning framework to support both symbolic and audio-based temporal controls. This enables precise influence over the generated music throughout its duration.

```mermaid
flowchart TD
    A["User Inputs"] --> B{{"JascoConditioningProvider"}}
    
    B --> C["Text Description"]
    B --> D["Chord Progression"]
    B --> E["Melody Contour"]
    B --> F["Drum Pattern"]
    
    C --> G("Text Conditioners")
    D --> H("ChordsEmbConditioner")
    E --> I("MelodyConditioner")
    F --> J("DrumsConditioner")
    
    G --> K[["Combined Conditioning"]]
    H --> K
    I --> K
    J --> K
    
    K --> L["JASCO Generation Model"]
    
    L --> M["Generated Music"]
```

Sources: [audiocraft/modules/jasco_conditioners.py:15-304]()

## Supported Conditioning Types

JASCO supports four distinct types of conditioning:

1. **Text Description**: Global description of the desired music
2. **Chord Progression**: Temporal harmonic structure
3. **Melody**: Pitch contour over time
4. **Drums**: Rhythmic patterns

Each conditioning type is processed by a specialized conditioner that transforms the raw input into embeddings that guide the generation process.

Sources: [docs/JASCO.md:4-7](), [audiocraft/modules/jasco_conditioners.py:15-304]()

## Conditioning Classes Architecture

The JASCO conditioning system is built on several specialized conditioner classes that each handle a specific type of conditioning signal:

```mermaid
classDiagram
    class BaseConditioner {
        +dimension: int
        +output_dim: int
        +tokenize(x): ConditionType
        +forward(x): ConditionType
    }
    
    class ConditioningProvider {
        +conditioners: Dict
        +tokenize(inputs): Dict
    }
    
    class JascoConditioningProvider {
        +chords_card: int
        +sequence_length: int
        +melody_dim: int
        +null_chord: int
        +tokenize(inputs): Dict
        +_collate_symbolic(samples): Dict
    }
    
    class MelodyConditioner {
        +card: int
        +out_dim: int
        +device: str
        +tokenize(x): SymbolicCondition
        +forward(x): ConditionType
    }
    
    class ChordsEmbConditioner {
        +card: int
        +emb: Embedding
        +device: str
        +tokenize(x): SymbolicCondition
        +forward(x): ConditionType
    }
    
    class WaveformConditioner {
        +dimension: int
        +output_dim: int
        +tokenize(x): WavCondition
    }
    
    class DrumsConditioner {
        +demucs: Model
        +stem_idx: int
        +blurring_factor: int
        +cache: EmbeddingCache
        +tokenize(x): WavCondition
        +_get_drums_stem(wav): Tensor
        +_extract_coarse_drum_codes(wav): Tensor
    }
    
    BaseConditioner <|-- MelodyConditioner
    BaseConditioner <|-- ChordsEmbConditioner
    BaseConditioner <|-- WaveformConditioner
    WaveformConditioner <|-- DrumsConditioner
    ConditioningProvider <|-- JascoConditioningProvider
```

Sources: [audiocraft/modules/jasco_conditioners.py:15-304]()

## Detailed Conditioning Types

### 1. Melody Conditioning

The `MelodyConditioner` class handles melody conditioning from pre-computed salience matrices. These matrices represent the likelihood of a pitch being present at each time step.

```mermaid
flowchart LR
    A["Salience Matrix
    (pitch probabilities over time)"] --> B["MelodyConditioner"]
    B --> C["Melody Embeddings"]
    C --> D["Conditioning for Generation"]
```

Key features:
- Processes pre-computed salience matrices (dimensions: pitches × time)
- Projects melody information to the required output dimensionality
- Outputs embeddings that capture the melodic contour

Sources: [audiocraft/modules/jasco_conditioners.py:15-33]()

### 2. Chord Conditioning

The `ChordsEmbConditioner` embeds chord symbols into a continuous vector space, enabling the model to understand and follow harmonic progressions.

```mermaid
flowchart LR
    A["Chord Progression
    (chord labels with timestamps)"] --> B["ChordsEmbConditioner"]
    B --> C["Chord Embeddings"]
    C --> D["Conditioning for Generation"]
```

Key features:
- Represents chord symbols as discrete tokens
- Uses an embedding layer to map chord tokens to a continuous space
- Supports a vocabulary of chord types plus a null chord for dropout

Sources: [audiocraft/modules/jasco_conditioners.py:36-56]()

### 3. Drums Conditioning

The `DrumsConditioner` extracts drum patterns from audio waveforms, enabling rhythmic control of the generated music.

```mermaid
flowchart TD
    A["Audio Waveform"] --> B["Stem Separation (Demucs)"]
    B --> C["Drums Stem"]
    C --> D["Compression Model Encoder"]
    D --> E["Coarse Quantization"]
    E --> F["Temporal Blurring"]
    F --> G["Drum Embeddings"]
    G --> H["Conditioning for Generation"]
```

Key features:
- Uses Demucs for drum stem separation
- Applies compression model encoding for feature extraction
- Applies temporal blurring to smooth the representation
- Supports caching for efficient processing of frequently used drum patterns

Sources: [audiocraft/modules/jasco_conditioners.py:59-214]()

## JascoConditioningProvider

The `JascoConditioningProvider` class orchestrates the various conditioners, handling the preparation and management of conditioning signals for the JASCO model.

Key responsibilities:
- Manages multiple conditioners (melody, chords, drums, text)
- Collates symbolic conditioning data from multiple samples
- Handles null conditioning for inference support
- Pads sequences to appropriate lengths

The provider's tokenization process prepares batch inputs for the model:

```mermaid
flowchart TD
    A["List of ConditioningAttributes"] --> B["JascoConditioningProvider.tokenize()"]
    B --> C["Collate Text Conditions"]
    B --> D["Collate Waveform Conditions"]
    B --> E["Collate Symbolic Conditions"]
    
    E --> F{"Symbolic Type"}
    F -- "Chords" --> G["Pad chord sequences"]
    F -- "Melody" --> H["Stack melody matrices"]
    
    C --> I["Apply Text Conditioners"]
    D --> J["Apply Waveform Conditioners"]
    G --> K["Apply Chord Conditioner"]
    H --> L["Apply Melody Conditioner"]
    
    I --> M["Tokenized Conditioning Dict"]
    J --> M
    K --> M
    L --> M
```

Sources: [audiocraft/modules/jasco_conditioners.py:216-300]()

## Data Formats

The JASCO conditioning system works with several specialized data containers:

| Container | Purpose | Content |
|-----------|---------|---------|
| `ConditioningAttributes` | Main container for all conditioning | Text, symbolic data, waveforms |
| `SymbolicCondition` | Container for symbolic conditioning | Melody matrices, chord tokens |
| `WavCondition` | Container for audio-based conditioning | Waveforms, sample rates, paths |

Each conditioner expects inputs in specific formats:

1. **Melody**: Salience matrix with shape (pitch bins × time steps)
2. **Chords**: Integer tokens representing chord types at each time step
3. **Drums**: Audio waveform that will be processed for drum pattern extraction

Sources: [audiocraft/modules/jasco_conditioners.py:6-8]()

## Usage Example

The JASCO conditioning system is typically used through the JASCO model's API, as shown in this simplified example:

```python
# Load the JASCO model
model = JASCO.get_pretrained('facebook/jasco-chords-drums-melody-400M')

# Set generation parameters
model.set_generation_params(cfg_coef_all=1.5, cfg_coef_txt=3.0)

# Define text prompt
text = "Strings, woodwind, orchestral, symphony."

# Define chord progression as (chord, timestamp) pairs
chords = [('C', 0.0), ('D', 2.0), ('F', 4.0), ('Ab', 6.0), ('Bb', 7.0), ('C', 8.0)]

# Generate music with combined conditioning
output = model.generate_music(
    descriptions=[text], 
    chords=chords, 
    drums_wav=drums_waveform,  # Optional
    drums_sample_rate=sr,      # Optional
    melody_salience_matrix=melody,  # Optional
    progress=True
)
```

The conditioning system internally processes each input type, tokenizes it through the appropriate conditioner, and provides the combined conditioning to guide the generation process.

Sources: [demos/jasco_demo.ipynb:27-328]()

## Implementation Details

### Chord Conditioning

Chord conditioning uses an embedding table to convert chord tokens to vectors:

```
ChordsEmbConditioner
├── Vocabulary: chord_card + 1 (extra token for null chord)
├── Embedding dimension: out_dim
└── Process flow:
    1. Receive chord tokens at each time step
    2. Apply embedding lookup
    3. Generate mask for valid positions
    4. Return embeddings and mask
```

Sources: [audiocraft/modules/jasco_conditioners.py:36-56]()

### Melody Conditioning

Melody conditioning processes pre-computed salience matrices:

```
MelodyConditioner
├── Input: Salience matrix (melody_dim × sequence_length)
├── Output dimension: out_dim
└── Process flow:
    1. Permute dimensions for proper processing
    2. Apply projection to target dimension
    3. Generate mask for valid positions
    4. Return embeddings and mask
```

Sources: [audiocraft/modules/jasco_conditioners.py:15-33]()

### Drums Conditioning

Drums conditioning is the most complex, involving stem separation and feature extraction:

```
DrumsConditioner
├── Dependencies: Demucs for stem separation
├── Optional: Embedding cache for efficiency
└── Process flow:
    1. Separate drums stem from input audio
    2. Encode with compression model
    3. Quantize to coarse codebook
    4. Apply temporal blurring
    5. Project to target dimension
    6. Return embeddings and mask
```

The drums conditioner includes several helper methods for processing audio and caching results, optimizing performance for repeated conditioning signals.

Sources: [audiocraft/modules/jasco_conditioners.py:59-214]()

## Integration with JASCO Model

The conditioning system integrates with the JASCO model through the following flow:

```mermaid
flowchart LR
    A["User Input
    (Text, Chords, Melody, Drums)"] --> B["JASCO.generate_music()"]
    
    B --> C["JascoConditioningProvider"]
    C --> D["Individual Conditioners"]
    D --> E["Tokenized Conditioning"]
    
    E --> F["JASCO Flow Matching Model"]
    F --> G["Generated Audio Tokens"]
    G --> H["EnCodec Decoder"]
    H --> I["Generated Music"]
```

The conditioning signals provide both global and local control over the generation process, allowing JASCO to produce music that follows the specified characteristics throughout its duration.

Sources: [docs/JASCO.md:4-7](), [demos/jasco_demo.ipynb:27-328]()

---

# Page: Training Infrastructure

# Training Infrastructure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [audiocraft/__init__.py](audiocraft/__init__.py)
- [audiocraft/optim/fsdp.py](audiocraft/optim/fsdp.py)
- [audiocraft/solvers/musicgen.py](audiocraft/solvers/musicgen.py)
- [config/solver/musicgen/default.yaml](config/solver/musicgen/default.yaml)
- [docs/WATERMARKING.md](docs/WATERMARKING.md)

</details>



This document describes the training infrastructure used in AudioCraft for training audio generation models such as MusicGen, AudioGen, MAGNeT, and JASCO. It covers the solver architecture, distributed training capabilities, optimization strategies, and data management systems that enable efficient training of large generative audio models.

For information about specific model architectures, see [Core Models](#2). For information about training datasets, see [Utilities and Tools](#7).

## Overview of Training Infrastructure

AudioCraft implements a comprehensive training infrastructure centered around solver classes that handle the training loop, optimization, distributed training, and evaluation. The infrastructure is designed to efficiently train large language models for audio generation while managing complexities like gradient accumulation, mixed precision, and distributed training.

```mermaid
flowchart TD
    A["Dora Configuration"] --> B["StandardSolver"]
    B --> C["MusicGenSolver"]
    B --> D["MagnetSolver"]
    B --> E["JascoSolver"]
    B --> F["WatermarkSolver"]
    
    G["FSDP Wrapper"] --> C
    G --> D
    G --> E
    G --> F
    
    H["DataLoaders"] --> B
    I["Optimizer/LR Scheduler"] --> B
    J["Checkpoint Manager"] --> B
    
    K["EMA (Exponential Moving Average)"] --> B
    
    style B fill:#ddd,stroke:#000
    style G fill:#ddd,stroke:#000
```

Sources: [audiocraft/solvers/musicgen.py:32-102](), [docs/WATERMARKING.md:18-21](), [audiocraft/optim/fsdp.py:52-117]()

## Solver Architecture

The training infrastructure is built around the concept of "solvers" which manage the training process for different model types.

### StandardSolver

The `StandardSolver` serves as the base class for all model-specific solvers. It implements common functionality such as:

- Training and evaluation loops
- Checkpoint saving and loading
- Logging and metrics tracking
- Optimization setup
- Distributed training coordination

### Model-Specific Solvers

AudioCraft provides specialized solvers for each model type:

- **MusicGenSolver**: Training system for text-to-music generation models
- **MagnetSolver**: For MAGNeT non-autoregressive text-to-audio models
- **JascoSolver**: For JASCO models with fine-grained control capabilities
- **WatermarkSolver**: For AudioSeal watermarking models

Each solver extends the base solver with model-specific training logic, loss functions, and data processing.

```mermaid
classDiagram
    class StandardSolver {
        +initialize_optimization()
        +build_model()
        +build_dataloaders()
        +train()
        +evaluate()
        +log_progress()
        +save_checkpoint()
        +load_checkpoint()
    }
    
    class MusicGenSolver {
        +run_step()
        +generate_audio()
        +evaluate_audio_generation()
        +_compute_cross_entropy()
    }
    
    class MagnetSolver {
        +specific_methods()
    }
    
    class JascoSolver {
        +specific_methods()
    }
    
    class WatermarkSolver {
        +specific_methods()
    }
    
    StandardSolver <|-- MusicGenSolver
    StandardSolver <|-- MagnetSolver
    StandardSolver <|-- JascoSolver
    StandardSolver <|-- WatermarkSolver
```

Sources: [audiocraft/solvers/musicgen.py:32-35](), [audiocraft/__init__.py:10-21](), [CHANGELOG.md:17-17]()

## Configuration System

AudioCraft uses the Dora framework for configuration management. Each solver and its components are configured through YAML files.

### Configuration Files

Configurations are defined in YAML files in the `config/` directory, structured hierarchically:

- Base configurations: `config/solver/default.yaml`
- Model-specific configurations: `config/solver/musicgen/default.yaml`
- Specialized configurations: `config/solver/watermark/robustness.yaml`

### Key Configuration Parameters

Key parameters for training infrastructure include:

| Parameter | Description | Location |
|-----------|-------------|----------|
| `optim.epochs` | Total number of training epochs | solver config |
| `optim.updates_per_epoch` | Updates per epoch | solver config |
| `optim.lr` | Learning rate | solver config |
| `optim.max_norm` | Gradient clipping norm | solver config |
| `fsdp.use` | Enable FSDP distributed training | solver config |
| `fsdp.sharding_strategy` | FSDP sharding strategy | solver config |
| `autocast` | Enable mixed precision | solver config |
| `dataset.batch_size` | Batch size for training | solver config |
| `cache.path` | Path for caching training data | solver config |

For example, a typical configuration for MusicGen includes:

```yaml
optim:
  epochs: 200
  updates_per_epoch: 2000
  lr: 1e-4
  optimizer: adamw
  max_norm: 1.0
```

Sources: [config/solver/musicgen/default.yaml:118-129](), [audiocraft/solvers/musicgen.py:39-47]()

## Distributed Training with FSDP

AudioCraft uses PyTorch's Fully Sharded Data Parallel (FSDP) system for efficient distributed training of large models across multiple GPUs.

### FSDP Overview

FSDP is a distributed training technique that shards model parameters, gradients, and optimizer states across data-parallel workers, enabling training of larger models with lower memory requirements per GPU.

```mermaid
flowchart LR
    subgraph "GPU 0"
        A["Model Shard 1"]
    end
    
    subgraph "GPU 1"
        B["Model Shard 2"]
    end
    
    subgraph "GPU 2"
        C["Model Shard 3"]
    end
    
    subgraph "GPU 3"
        D["Model Shard 4"]
    end
    
    A <--> B
    A <--> C
    A <--> D
    B <--> C
    B <--> D
    C <--> D
```

### FSDP Implementation in AudioCraft

AudioCraft provides a wrapper function `wrap_with_fsdp` that handles the complexity of setting up FSDP:

- Defines mixed precision configurations
- Supports different sharding strategies
- Handles module wrapping policies
- Fixes issues with state dict loading and saving

Key FSDP options include:

| Parameter | Description | Options |
|-----------|-------------|---------|
| `param_dtype` | Data type for parameters | float32, float16, bfloat16 |
| `reduce_dtype` | Data type for gradient reduction | float32, float16, bfloat16 |
| `sharding_strategy` | How to shard the model | no_shard, shard_grad_op, full_shard |
| `per_block` | Whether to wrap at module level | true, false |

Sources: [audiocraft/optim/fsdp.py:52-117](), [audiocraft/solvers/musicgen.py:114-118](), [audiocraft/optim/fsdp.py:77-108]()

## Training Pipeline

The training pipeline in AudioCraft manages the entire process from data loading to model evaluation.

```mermaid
flowchart TD
    A["Configuration"] --> B["Solver Initialization"]
    B --> C["Model Building"]
    C --> D["Data Loading"]
    D --> E["Optimization Setup"]
    
    subgraph "Training Loop"
        F["Forward Pass"] --> G["Loss Calculation"]
        G --> H["Backward Pass"]
        H --> I["Gradient Clipping"]
        I --> J["Optimizer Step"]
        J --> K["LR Scheduler Step"]
        K --> L["EMA Update"]
        L --> M["Checkpoint Saving"]
        M --> F
    end
    
    E --> F
    
    F --> N["Periodic Evaluation"]
    N --> O["Audio Generation"]
    O --> P["Metrics Computation"]
    P --> F
```

### Training Stages

The AudioCraft training pipeline includes several stages:

1. **Model Building**: Creating the model architecture (e.g., MusicGen, JASCO)
2. **Dataloader Creation**: Setting up dataset loaders with appropriate configurations
3. **Optimization Setup**: Configuring optimizers, learning rate schedulers, and mixed precision
4. **Training Loop**: Executing forward and backward passes with loss computation
5. **Evaluation**: Periodically evaluating the model on validation data
6. **Generation**: Generating audio samples to monitor training progress
7. **Checkpointing**: Saving model state for resumption and deployment

### Optimization Strategies

AudioCraft implements several optimization strategies:

- **Mixed Precision Training**: Using lower precision (float16/bfloat16) to accelerate training and reduce memory usage
- **Gradient Clipping**: Preventing exploding gradients with norm-based clipping
- **Exponential Moving Average (EMA)**: Maintaining a moving average of model weights for better stability
- **Learning Rate Scheduling**: Supporting various LR scheduling strategies

Sources: [audiocraft/solvers/musicgen.py:114-139](), [audiocraft/solvers/musicgen.py:362-442](), [config/solver/musicgen/default.yaml:118-131]()

## Data Loading and Caching

AudioCraft implements efficient data loading and caching mechanisms to optimize training performance.

### Data Loading

The system uses PyTorch's DataLoader with custom datasets:
- `AudioDataset`: Base class for audio datasets
- `MusicDataset`: Specialized dataset for music data with metadata

### Batch Caching

To improve efficiency, AudioCraft implements batch caching:

```mermaid
flowchart TD
    A["Data Source"] --> B{"Cache Enabled?"}
    B -->|"Yes (First Run)"| C["CachedBatchWriter"]
    B -->|"No"| D["Standard DataLoader"]
    C --> E["Disk Cache"]
    E --> F["CachedBatchLoader"]
    B -->|"Yes (Subsequent Runs)"| F
    F --> G["Training Process"]
    D --> G
```

The caching system works in two modes:
1. **Write Mode**: Processes data once and saves to disk
2. **Read Mode**: Reads pre-processed batches from disk, avoiding repeated computation

This approach is particularly useful for:
- Computationally expensive preprocessing (e.g., audio encoding)
- Repeated training runs on the same data
- Fine-tuning experiments

Key configuration parameters for caching:

| Parameter | Description |
|-----------|-------------|
| `cache.path` | Path to store cached batches |
| `cache.write` | Whether to write cache (True) or read from cache (False) |
| `cache.write_shard` | Shard index for parallel cache writing |
| `cache.write_num_shards` | Total number of shards for parallel cache writing |

Sources: [audiocraft/solvers/musicgen.py:50-63](), [audiocraft/solvers/musicgen.py:253-361](), [config/solver/musicgen/default.yaml:31-35]()

## Example Training Command

To train a model using this infrastructure, you would use the Dora framework with appropriate configuration:

```bash
dora run solver=musicgen/default dset=audio/my_dataset
```

For distributed training with FSDP:

```bash
dora run solver=musicgen/default dset=audio/my_dataset fsdp.use=true fsdp.sharding_strategy=shard_grad_op
```

Sources: [docs/WATERMARKING.md:27-34]()

---

# Page: Solvers and Training Pipelines

# Solvers and Training Pipelines

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [audiocraft/solvers/musicgen.py](audiocraft/solvers/musicgen.py)
- [config/solver/musicgen/default.yaml](config/solver/musicgen/default.yaml)
- [config/solver/musicgen/musicgen_style_32khz.yaml](config/solver/musicgen/musicgen_style_32khz.yaml)
- [config/teams/labs.yaml](config/teams/labs.yaml)

</details>



## Purpose and Scope

This document explains the training infrastructure in AudioCraft, specifically focusing on the solver classes and training pipelines used to train the various audio generation models. Solvers coordinate the training, evaluation, and generation processes, handling data loading, model building, optimization, and evaluation metrics.

For information about the models themselves, see [Core Models](#2). For details on the conditioning systems, see [Conditioning Systems](#4). For distributed training specifics, see [FSDP and Distributed Training](#5.2).

## Solver Architecture

The AudioCraft framework uses a hierarchy of solver classes to implement training pipelines for different model types. All solvers inherit from a common `StandardSolver` base class.

```mermaid
graph TD
    A["StandardSolver"] --> B["MusicGenSolver"]
    A --> C["MagnetSolver"]
    A --> D["JascoSolver"] 
    A --> E["WatermarkSolver"]
    
    B --> F["build_model()"]
    B --> G["build_dataloaders()"]
    B --> H["run_step()"]
    B --> I["train()"]
    B --> J["evaluate()"]
    B --> K["generate()"]
```

Sources:
- [audiocraft/solvers/musicgen.py:32-49]()

## MusicGenSolver

The `MusicGenSolver` is the primary implementation for training models like MusicGen and MusicGen-Style. It handles the interaction between the compression model (EnCodec) and the language model.

```mermaid
graph TD
    A["MusicGenSolver"] --> B["CompressionModel\n(EnCodec)"]
    A --> C["LMModel\n(TransformerLM)"]
    A --> D["ConditioningProvider"]
    A --> E["Optimizer\n(AdamW/DAdam)"]
    A --> F["LRScheduler\n(Cosine)"]
    
    B --> G["encode()"]
    B --> H["decode()"]
    
    C --> I["compute_predictions()"]
    C --> J["generate()"]
    
    A --> K["_prepare_tokens_and_attributes()"]
    A --> L["_compute_cross_entropy()"] 
    A --> M["run_generate_step()"]
    A --> N["evaluate_audio_generation()"]
```

Sources:
- [audiocraft/solvers/musicgen.py:140-166]()
- [audiocraft/solvers/musicgen.py:114-139]()

## Training Pipeline Workflow

The training pipeline follows a standard pattern with audio-specific components:

```mermaid
flowchart TD
    A["Configuration\n(OmegaConf)"] --> B["Model Building"]
    B --> C["Optimizer Setup"]
    C --> D["Training Loop"]
    D --> E["Evaluation"]
    D --> F["Sample Generation"]
    
    subgraph "Model Building"
        B1["load_compression_model()"]
        B2["get_lm_model()"]
    end
    
    B --> B1
    B --> B2
    
    subgraph "Optimizer Setup"
        C1["get_optimizer()"]
        C2["get_lr_scheduler()"]
        C3["wrap_with_fsdp()"]
        C4["register_ema()"]
    end
    
    C --> C1
    C --> C2
    C --> C3
    C --> C4
    
    subgraph "Training Loop Steps"
        D1["_prepare_tokens_and_attributes()"]
        D2["compute_predictions()"]
        D3["_compute_cross_entropy()"]
        D4["backward()"]
        D5["optimizer.step()"]
        D6["lr_scheduler.step()"]
    end
    
    D --> D1
    D1 --> D2
    D2 --> D3
    D3 --> D4
    D4 --> D5
    D5 --> D6
```

Sources:
- [audiocraft/solvers/musicgen.py:140-166]() - Model Building
- [audiocraft/solvers/musicgen.py:114-139]() - Optimizer Setup
- [audiocraft/solvers/musicgen.py:363-441]() - Training Loop

## Audio Token Processing

A critical part of the training process is preparing audio tokens from raw audio:

```mermaid
flowchart LR
    A["Audio Batch + Metadata"] --> B["_prepare_tokens_and_attributes()"]
    B --> C["_get_audio_tokens()"]
    C --> D["compression_model.encode()"]
    D --> E["Audio Tokens"]
    
    F["Metadata"] --> G["to_condition_attributes()"]
    G --> H["condition_provider.tokenize()"]
    H --> I["condition_provider()"]
    I --> J["Condition Tensors"]
    
    E --> K["model.compute_predictions()"]
    J --> K
    K --> L["_compute_cross_entropy()"]
    L --> M["Loss"]
```

Sources:
- [audiocraft/solvers/musicgen.py:259-361]()
- [audiocraft/solvers/musicgen.py:219-251]()

## Generation Process

The generation process produces audio samples from text prompts and optional audio prompts:

```mermaid
flowchart TD
    A["run_generate_step()"] --> B["prepare_attributes()"]
    A --> C["prepare_audio_prompt()"]
    C --> D["compression_model.encode()"]
    D --> E["prompt_tokens"]
    
    B --> F["model.generate()"]
    E --> F
    F --> G["gen_tokens"]
    
    G --> H["compression_model.decode()"]
    H --> I["gen_audio"]
    
    I --> J["SampleManager"]
    J --> K["add_samples()"]
```

Sources:
- [audiocraft/solvers/musicgen.py:444-509]()
- [audiocraft/solvers/musicgen.py:510-616]()

## Caching System

The solver includes a caching system to improve training efficiency:

```mermaid
flowchart LR
    A["Audio Data"] --> B["_prepare_tokens_and_attributes()"] 
    B --> C["_get_audio_tokens()"]
    C --> D["CachedBatchWriter.save()"]
    D --> E["Disk Cache"]
    
    F["CachedBatchLoader"] --> G["load()"]
    E --> G
    G --> H["Training Loop"]
```

Sources:
- [audiocraft/solvers/musicgen.py:50-63]()
- [audiocraft/solvers/musicgen.py:349-359]()

## Evaluation Metrics

The solver supports various metrics for assessing audio quality:

```mermaid
flowchart TD
    A["evaluate_audio_generation()"] --> B["FAD Metric"]
    A --> C["KL Divergence Metric"]
    A --> D["Text Consistency Metric"]
    A --> E["Chroma Cosine Similarity"]
    
    B --> F["fad.update()"]
    C --> G["kldiv.update()"]
    D --> H["text_consistency.update()"]
    E --> I["chroma_cosine.update()"]
    
    F --> J["fad.compute()"]
    G --> K["kldiv.compute()"]
    H --> L["text_consistency.compute()"]
    I --> M["chroma_cosine.compute()"]
    
    J --> N["Evaluation Results"]
    K --> N
    L --> N
    M --> N
```

Sources:
- [audiocraft/solvers/musicgen.py:636-749]()

## Key Configuration Options

The training process is controlled by YAML configuration files. Here are the key parameters:

| Parameter | Description | Default |
|-----------|-------------|---------|
| `autocast` | Enable automatic mixed precision | `true` |
| `autocast_dtype` | Data type for mixed precision | `float16` |
| `compression_model_checkpoint` | Path to pretrained EnCodec model | Required |
| `sample_rate` | Audio sample rate | Model-dependent |
| `channels` | Number of audio channels | Model-dependent |
| `dataset.batch_size` | Batch size for training | `128` |
| `dataset.segment_duration` | Duration of audio segments in seconds | `30` |
| `optim.epochs` | Number of training epochs | `200` |
| `optim.lr` | Learning rate | Model-dependent |
| `optim.max_norm` | Gradient clipping norm | `1.0` |
| `optim.optimizer` | Optimizer type (adamw, dadam) | `adamw` |
| `schedule.lr_scheduler` | LR scheduler type | Model-dependent |
| `fsdp.use` | Enable Fully Sharded Data Parallel | `false` |
| `cache.path` | Path for token cache | Empty (disabled) |
| `generate.lm.use_sampling` | Use sampling for generation | `false` |
| `generate.lm.top_k` | Top-k sampling parameter | `0` |
| `generate.lm.top_p` | Top-p sampling parameter | `0.0` |

Sources:
- [config/solver/musicgen/default.yaml]()
- [config/solver/musicgen/musicgen_style_32khz.yaml]()

## Solver Initialization and State Management

The solver manages various stateful components and handles checkpoint loading and saving:

```mermaid
flowchart TD
    A["__init__()"] --> B["initialize_optimization()"]
    B --> C["register_stateful()"]
    C --> D["register_best_state()"]
    
    E["load_state_dict()"] --> F["model.load_state_dict()"]
    E --> G["optimizer.load_state_dict()"]
    E --> H["lr_scheduler.load_state_dict()"]
    
    I["train()"] --> J["run_step()"]
    J --> K["save_checkpoint()"]
```

Sources:
- [audiocraft/solvers/musicgen.py:39-63]()
- [audiocraft/solvers/musicgen.py:114-139]()
- [audiocraft/solvers/musicgen.py:182-217]()

## Using Solvers for Inference

The solvers provide utilities for loading pretrained models for inference:

```mermaid
flowchart LR
    A["get_eval_solver_from_sig()"] --> B["get_solver_from_sig()"]
    B --> C["load_best=True"]
    B --> D["disable_fsdp=True"]
    C --> E["Solver for Inference"]
    D --> E
    E --> F["model.eval()"]
    F --> G["run_generate_step()"]
```

Sources:
- [audiocraft/solvers/musicgen.py:65-100]()
- [audiocraft/solvers/musicgen.py:444-509]()

## Summary

The AudioCraft training infrastructure provides a comprehensive framework for training audio generation models. The solvers, particularly `MusicGenSolver`, handle the complex interaction between compression models and language models, managing data preparation, optimization, evaluation, and generation.

The configuration system allows for flexible customization of training parameters, while features like caching, FSDP, and EMA contribute to efficient and stable training.

---

# Page: FSDP and Distributed Training

# FSDP and Distributed Training

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [audiocraft/__init__.py](audiocraft/__init__.py)
- [audiocraft/optim/fsdp.py](audiocraft/optim/fsdp.py)
- [docs/WATERMARKING.md](docs/WATERMARKING.md)

</details>



## Overview

This document covers the Fully Sharded Data Parallel (FSDP) implementation in AudioCraft, which enables efficient distributed training of large language models for audio generation. FSDP is a critical component of the training infrastructure that allows AudioCraft models like MusicGen, MAGNeT, and JASCO to be trained on multiple GPUs with memory optimization.

For information about the broader training infrastructure and solvers, see [Solvers and Training Pipelines](#5.1).

Sources: [audiocraft/optim/fsdp.py:1-207](), [CHANGELOG.md:27-27]()

## FSDP Architecture in AudioCraft

AudioCraft implements a wrapper around PyTorch's native FSDP to provide a more convenient API and to handle various edge cases specific to training audio generation models.

```mermaid
flowchart TB
    subgraph "AudioCraft FSDP Architecture"
        A["wrap_with_fsdp()"] --> B["_FSDPFixStateDict"]
        B --> C["torch.distributed.fsdp.FSDP"]
        
        D["purge_fsdp()"] --> B
        E["switch_to_full_state_dict()"] --> B
        
        F["_fix_post_backward_hook()"] --- B
        
        G["Model Modules"] --> A
        B --> H["Sharded Model Parameters"]
    end
    
    subgraph "Configuration Options"
        I["Sharding Strategy"]
        J["Mixed Precision Config"]
        K["Block Classes for Wrapping"]
    end
    
    I --> A
    J --> A
    K --> A
```

The FSDP implementation in AudioCraft consists of several key components:

1. **`wrap_with_fsdp`**: The main entry point for wrapping a model with FSDP. It applies the appropriate configuration and wrapping policies.
   
2. **`_FSDPFixStateDict`**: A custom implementation that extends PyTorch's FSDP to fix issues with state dictionary handling.

3. **`purge_fsdp`**: A utility to clear the cached shards inside the model, which is useful when switching to the best state or EMA model.

4. **`switch_to_full_state_dict`**: A context manager to temporarily switch to full state dictionaries for checkpointing.

5. **`_fix_post_backward_hook`**: A function that fixes post-backward hooks to work correctly with gradient checkpointing.

Sources: [audiocraft/optim/fsdp.py:51-117](), [audiocraft/optim/fsdp.py:148-181](), [audiocraft/optim/fsdp.py:120-146](), [audiocraft/optim/fsdp.py:36-48](), [audiocraft/optim/fsdp.py:186-206]()

## FSDP Configuration Options

AudioCraft provides several configuration options for FSDP:

### Sharding Strategies

```mermaid
flowchart LR
    A["ShardingStrategy"] --> B["NO_SHARD"]
    A --> C["SHARD_GRAD_OP"]
    A --> D["FULL_SHARD (Not fully supported)"]
    
    subgraph "Memory Efficiency"
        B -.- E["Low"]
        C -.- F["Medium"]
        D -.- G["High"]
    end
    
    subgraph "Communication Overhead"
        B -.- H["Low"]
        C -.- I["Medium"]
        D -.- J["High"]
    end
```

FSDP supports three sharding strategies with different trade-offs:

1. **`NO_SHARD`**: Parameters are not sharded but gradients and optimizer states are. This requires the least communication but doesn't reduce memory usage for parameters.

2. **`SHARD_GRAD_OP`**: Parameters and gradients are sharded, but full parameters are broadcast during the forward pass. This provides a balance between memory efficiency and communication overhead.

3. **`FULL_SHARD`**: Parameters, gradients, and optimizer states are fully sharded. This provides the highest memory efficiency but requires the most communication. Note that this option is not fully supported in AudioCraft as it requires additional work for generation tasks.

### Mixed Precision

AudioCraft allows configuring different precision types for parameters, gradient reduction, and buffers:

| Component | Available Precisions | Purpose |
|-----------|---------------------|---------|
| param_dtype | float32, float16, bfloat16 | Precision for model parameters |
| reduce_dtype | float32, float16, bfloat16 | Precision for gradient reduction |
| buffer_dtype | float32, float16, bfloat16 | Precision for model buffers |

### Module Wrapping Policy

FSDP can wrap specific module types rather than the entire model:

```mermaid
flowchart TD
    A["Model"] --> B["wrap_with_fsdp()"]
    B --> C["FSDP Wrapped Model"]
    
    D["Default Block Classes"] --> E["StreamingTransformerLayer"]
    D --> F["ConditioningProvider"]
    
    G["auto_wrap_policy"] --> H["ModuleWrapPolicy"]
    H --> D
    
    H --> B
```

By default, AudioCraft wraps `StreamingTransformerLayer` and `ConditioningProvider` modules with FSDP. This provides a good balance between communication overhead and memory efficiency by treating these blocks as atomic units for sharding.

Sources: [audiocraft/optim/fsdp.py:65-69](), [audiocraft/optim/fsdp.py:71-81](), [audiocraft/optim/fsdp.py:94-98]()

## State Dictionary Handling

One of the challenges with FSDP is handling model state dictionaries for checkpointing and loading. AudioCraft provides custom solutions to these challenges:

```mermaid
flowchart TB
    subgraph "State Dictionary Handling"
        A["Model State"] --> B["FSDP.state_dict()"]
        B --> C{"State Dict Type?"}
        
        C -->|"LOCAL_STATE_DICT"| D["Sharded State Dict"]
        C -->|"FULL_STATE_DICT"| E["Full State Dict"]
        
        F["_FSDPFixStateDict.state_dict()"] --> G["Filter ShardedTensors"]
        F --> H["Return Clean Dict"]
        
        I["_FSDPFixStateDict.load_state_dict()"] --> J{"State Dict Type?"}
        J -->|"FULL_STATE_DICT"| K["Standard Loading"]
        J -->|"LOCAL_STATE_DICT"| L["Manual Key Mapping"]
        
        K --> M["purge_fsdp()"]
        L --> M
    end
```

AudioCraft's state dictionary handling includes:

1. **Custom State Dictionary**: The `_FSDPFixStateDict` class provides a modified `state_dict()` method that filters out sharded tensors to ensure compatibility with standard PyTorch operations.

2. **Fixed Loading**: The custom `load_state_dict()` method handles both full and local state dictionaries, with special handling to map keys correctly by removing FSDP prefixes.

3. **Cache Purging**: After loading a state dictionary, the `purge_fsdp()` function is called to clear any cached shards, which is necessary when switching models during evaluation or when using EMA.

4. **Full State Dictionary Context**: The `switch_to_full_state_dict` context manager provides a convenient way to temporarily switch to full state dictionaries for checkpoint saving.

Sources: [audiocraft/optim/fsdp.py:148-181](), [audiocraft/optim/fsdp.py:120-146](), [audiocraft/optim/fsdp.py:36-48]()

## Integration with Training Infrastructure

FSDP is integrated with AudioCraft's training infrastructure, particularly with the solver classes for different models.

```mermaid
flowchart TB
    subgraph "Dora Framework"
        A["Configuration"] --> B["fsdp.use"]
        A --> C["fsdp.sharding_strategy"]
        A --> D["fsdp.param_dtype"]
        A --> E["fsdp.per_block"]
    end
    
    subgraph "Training Solvers"
        F["StandardSolver"] --> G["MusicGenSolver"]
        F --> H["MagnetSolver"]
        F --> I["JascoSolver"]
        F --> J["WatermarkSolver"]
    end
    
    K["is_fsdp_used()"] --> L["Check configuration"]
    
    M["Model"] --> N["wrap_with_fsdp()"]
    N --> O["FSDP Wrapped Model"]
    
    P["Solver.init_model()"] --> K
    K -->|"True"| N
    K -->|"False"| Q["Standard Model"]
    
    B --> K
```

Key points about integrating FSDP with AudioCraft's training infrastructure:

1. **Configuration**: FSDP usage and options are configured through the Dora configuration system, with settings like `fsdp.use`, `fsdp.sharding_strategy`, and `fsdp.param_dtype`.

2. **Solver Integration**: The solver classes check whether FSDP should be used via `is_fsdp_used()` and apply wrapping accordingly during model initialization.

3. **Device Coordination**: FSDP automatically handles device coordination across multiple GPUs, with each GPU handling a shard of the model parameters.

4. **Compatibility**: A fix was added in AudioCraft 1.3.0 to ensure compatibility with PyTorch 2.1.0, showing ongoing maintenance of the FSDP integration.

Sources: [audiocraft/optim/fsdp.py:22-29](), [audiocraft/optim/fsdp.py:51-117](), [CHANGELOG.md:27-27]()

## Special Considerations and Advanced Features

### Checkpointing with FSDP

AudioCraft implements a fix for gradient checkpointing when used with FSDP. The standard FSDP implementation can become confused during checkpointing because there is an additional forward pass during the backward pass. The fix in `_fix_post_backward_hook()` ensures that FSDP's training state tracking remains consistent.

### Memory Efficiency Trade-offs

The choice of sharding strategy has significant implications for memory usage and communication overhead:

| Sharding Strategy | Memory Efficiency | Communication Overhead | Use Case |
|-------------------|-------------------|------------------------|----------|
| NO_SHARD | Low | Low | Small models or when communication is a bottleneck |
| SHARD_GRAD_OP | Medium | Medium | Default for most AudioCraft models |
| FULL_SHARD | High | High | Not fully supported for generation tasks |

### Known Limitations

1. **FULL_SHARD Strategy**: This strategy is not fully supported for generation tasks as it would flush the weights for every time step during generation.

2. **State Dictionary Complexity**: State dictionary handling with FSDP can be complex, especially when working with EMA models or when saving checkpoints. AudioCraft provides utilities to make this easier but users should be aware of the potential pitfalls.

Sources: [audiocraft/optim/fsdp.py:186-206](), [audiocraft/optim/fsdp.py:87-90]()

## Usage Example

To use FSDP in an AudioCraft model, the configuration would typically include:

```yaml
# Example configuration snippet
fsdp:
  use: true
  sharding_strategy: "shard_grad_op"
  param_dtype: "bfloat16"
  reduce_dtype: "bfloat16"
  buffer_dtype: "float32"
  per_block: true
```

During model initialization, the model would be wrapped using:

```python
if is_fsdp_used():
    model = wrap_with_fsdp(cfg.fsdp, model, block_classes={StreamingTransformerLayer})
```

Sources: [audiocraft/optim/fsdp.py:51-117](), [audiocraft/optim/fsdp.py:22-29]()

---

# Page: Watermarking with AudioSeal

# Watermarking with AudioSeal

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [audiocraft/__init__.py](audiocraft/__init__.py)
- [audiocraft/grids/watermarking/__init__.py](audiocraft/grids/watermarking/__init__.py)
- [audiocraft/grids/watermarking/_explorers.py](audiocraft/grids/watermarking/_explorers.py)
- [audiocraft/grids/watermarking/audioseal.py](audiocraft/grids/watermarking/audioseal.py)
- [audiocraft/grids/watermarking/kbits.py](audiocraft/grids/watermarking/kbits.py)
- [audiocraft/optim/fsdp.py](audiocraft/optim/fsdp.py)
- [docs/WATERMARKING.md](docs/WATERMARKING.md)

</details>



## Introduction

AudioSeal is a proactive localized watermarking system for audio implemented within the AudioCraft framework. It allows embedding imperceptible watermarks into audio files and detecting these watermarks even in the presence of various editing operations. AudioSeal is designed to address the growing concern of voice cloning and audio deepfakes by providing a robust method for marking and subsequently identifying generated audio content.

This document covers the implementation, training, and usage of AudioSeal within the AudioCraft framework. For information about the training infrastructure in general, see [Training Infrastructure](#5).

Sources: [docs/WATERMARKING.md:1-15](), [CHANGELOG.md:17-17]()

## Architecture Overview

AudioSeal consists of two main components: a generator that embeds watermarks into audio and a detector that identifies the presence of these watermarks. These components are jointly trained to optimize both watermark imperceptibility and detection robustness.

```mermaid
flowchart TD
    subgraph "AudioSeal System"
        A["Original Audio"] --> B["Generator (AudioSealWM)"]
        B --> C["Watermarked Audio"]
        
        subgraph "Augmentation Pipeline"
            C --> D["Audio Augmentations"]
            D --> E["Augmented Audio"]
        end
        
        E --> F["Detector (AudioSealDetector)"]
        F --> G["Detection Results"]
        
        H["Watermark Message/Bits"] --> B
    end
    
    I["Training Objective"] --> J["Imperceptibility Loss"]
    I --> K["Detection Accuracy Loss"]
    I --> L["Multi-bit Message Loss"]
```

The generator embeds a watermark (which may contain multiple bits of information) into the input audio while maintaining perceptual quality. The watermarked audio can undergo various augmentations to simulate real-world transformations and editing. The detector then attempts to identify the presence and content of the watermark in the potentially modified audio.

Sources: [docs/WATERMARKING.md:1-4](), [audiocraft/grids/watermarking/kbits.py:62-77]()

## Integration with AudioCraft

AudioSeal is integrated into the AudioCraft framework through the `WatermarkSolver` which implements the training pipeline. It wraps the `audioseal.AudioSealWM` generator and `audioseal.AudioSealDetector` detector components.

```mermaid
graph TD
    A["BaseGenModel"] --> B["MusicGen"]
    A --> C["AudioGen"]
    A --> D["MAGNeT"]
    A --> E["JASCO"]
    
    F["StandardSolver"] --> G["MusicGenSolver"]
    F --> H["MagnetSolver"]
    F --> I["JascoSolver"]
    F --> J["WatermarkSolver"]
    
    J --> K["audioseal.AudioSealWM"]
    J --> L["audioseal.AudioSealDetector"]
    
    M["FSDP Wrapper"] --> J
```

The `WatermarkSolver` provides the training infrastructure, including gradient calculation, optimization, and evaluation metrics specific to watermarking tasks. Like other solvers in AudioCraft, it supports distributed training through the Fully Sharded Data Parallel (FSDP) system.

Sources: [docs/WATERMARKING.md:18-20](), [audiocraft/optim/fsdp.py:1-207]()

## Training Pipeline

### Configuration

The training pipeline for AudioSeal is defined by configuration parameters that specify model architecture, optimization settings, and data augmentation strategies. Below are the key configuration components:

1. **Model Configuration**:
   - Number of watermark bits: Controls the information capacity of the watermark
   - Detector output dimension: Affects the detector's representational capacity

2. **Optimization Settings**:
   - Learning rate and scheduler
   - Batch size
   - Number of epochs
   - Seed values for reproducibility

3. **Data Augmentation**:
   - Audio transformations (speed, echo, noise, filtering, etc.)
   - Compression techniques (MP3, EnCodec)
   - Crop and padding settings

4. **Loss Function Weights**:
   - Adversarial loss
   - Feature matching loss
   - L1 loss
   - Mel-spectrogram loss
   - SI-SNR (Scale-Invariant Signal-to-Noise Ratio)
   - Watermark detection loss
   - Multi-bit message loss

Sources: [audiocraft/grids/watermarking/kbits.py:25-77](), [docs/WATERMARKING.md:25-40]()

### Training Process

The training process for AudioSeal balances two competing objectives:

1. **Imperceptibility**: Ensuring that the watermark does not noticeably degrade audio quality
2. **Robustness**: Ensuring the watermark can be detected even after various transformations or attacks

```mermaid
sequenceDiagram
    participant O as "Original Audio"
    participant G as "Generator"
    participant W as "Watermarked Audio"
    participant A as "Augmentation"
    participant D as "Detector"
    participant L as "Loss Calculation"
    
    O->>G: Input
    G->>W: Apply watermark
    W->>L: Calculate imperceptibility loss
    W->>A: Apply augmentations
    A->>D: Input augmented audio
    D->>L: Calculate detection loss
    L->>G: Update generator
    L->>D: Update detector
```

During each training iteration:
1. The generator embeds a watermark in the input audio
2. Imperceptibility losses (L1, mel-spectrogram, SI-SNR) are calculated between the original and watermarked audio
3. The watermarked audio undergoes random augmentations to simulate potential attacks
4. The detector attempts to identify the watermark in the augmented audio
5. Detection losses are calculated based on detection accuracy
6. The generator and detector are jointly updated to improve both imperceptibility and robustness

Sources: [audiocraft/grids/watermarking/kbits.py:47-61](), [docs/WATERMARKING.md:18-20]()

## Evaluation Metrics

AudioSeal's performance is evaluated using several metrics that assess both watermark imperceptibility and detection robustness:

| Metric | Description | Purpose |
|--------|-------------|---------|
| SI-SNR | Scale-Invariant Signal-to-Noise Ratio | Measures audio quality preservation |
| PESQ | Perceptual Evaluation of Speech Quality | Assesses perceptual quality of watermarked speech |
| Detection Accuracy | Percentage of correctly detected watermarks | Measures overall detection performance |
| Bit Accuracy | Percentage of correctly recovered watermark bits | Measures multi-bit message recovery |
| FNR | False Negative Rate | Rate of missed watermarks |
| FPR | False Positive Rate | Rate of falsely detected watermarks |
| Localization Accuracy | Accuracy in identifying watermarked segments | Measures temporal localization capability |

These metrics are tracked during both training and evaluation to monitor model performance and guide hyperparameter tuning.

Sources: [audiocraft/grids/watermarking/_explorers.py:13-13](), [audiocraft/grids/watermarking/_explorers.py:67-67](), [audiocraft/grids/watermarking/_explorers.py:102-111]()

## Watermarking Capabilities

### Single-Bit Watermarking

The basic watermarking capability involves embedding a binary flag (watermark present/absent) in the audio. This mode focuses on maximizing robustness against augmentations while maintaining audio quality.

### Multi-Bit Watermarking

AudioSeal also supports embedding multiple bits of information (up to 16 bits in the provided configuration), allowing for more complex watermarking schemes such as embedding creator IDs, creation timestamps, or other metadata.

The multi-bit configuration requires additional loss components:
- Multi-bit message loss (typically binary cross-entropy)
- Temperature parameter for controlling embedding distinctiveness

```mermaid
graph TD
    A["Original Audio"] --> B["AudioSealWM Generator"]
    C["Watermark Message (n bits)"] --> B
    B --> D["Watermarked Audio"]
    D --> E["Audio Augmentations"]
    E --> F["AudioSealDetector"]
    F --> G["Watermark Detection (yes/no)"]
    F --> H["Recovered Message Bits"]
    
    I["Training Losses"] --> J["Imperceptibility Losses"]
    I --> K["Detection Loss"]
    I --> L["Message Recovery Loss"]
```

The multi-bit configuration provides greater flexibility in watermarking applications but may require balancing between message capacity and robustness.

Sources: [audiocraft/grids/watermarking/kbits.py:62-66](), [audiocraft/grids/watermarking/_explorers.py:36-37]()

## Running the Training Pipeline

To train an AudioSeal model within the AudioCraft framework, you can use the Dora command-line interface:

```
dora run solver=watermark/robustness dset=audio/example
```

For customizing parameters:

```
dora run solver=watermark/robustness dset=audio/example sample_rate=24000
```

The training leverages the Fully Sharded Data Parallel (FSDP) system for efficient distributed training across multiple GPUs.

Sources: [docs/WATERMARKING.md:26-40]()

## Installation Requirements

To use AudioSeal within AudioCraft, you need:

1. AudioCraft version 1.4.0a1 or later with the [wm] extra
2. Alternatively, install the AudioSeal package separately
3. ffmpeg for AAC augmentation during training

These requirements ensure that all necessary components for watermarking are available during training and inference.

Sources: [docs/WATERMARKING.md:6-10](), [CHANGELOG.md:17-17]()

## Conclusion

AudioSeal provides a robust watermarking solution integrated within the AudioCraft framework. It enables embedding imperceptible watermarks in audio that can survive various transformations and editing operations, making it useful for identifying AI-generated audio content. The joint training of generator and detector components optimizes both imperceptibility and detection robustness, addressing the challenges of effective audio watermarking.

---

# Page: Demo Applications

# Demo Applications

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [assets/epic.wav](assets/epic.wav)
- [audiocraft/grids/musicgen/musicgen_stereo_finetune_32khz.py](audiocraft/grids/musicgen/musicgen_stereo_finetune_32khz.py)
- [audiocraft/utils/export_legacy.py](audiocraft/utils/export_legacy.py)
- [demos/musicgen_app.py](demos/musicgen_app.py)
- [demos/musicgen_style_app.py](demos/musicgen_style_app.py)
- [demos/musicgen_style_demo.ipynb](demos/musicgen_style_demo.ipynb)

</details>



This document describes the demo applications in the AudioCraft repository that provide user-friendly interfaces to the audio generation models. These applications allow users to interact with the models without writing code, showcasing their capabilities through web interfaces and Jupyter notebooks.

For information about the underlying models, see [Core Models](#2), and for details on conditioning mechanisms, see [Conditioning Systems](#4).

## Demo Applications Overview

AudioCraft provides three main demo applications:

1. **MusicGen App**: A web UI for text-to-music generation with optional melody conditioning
2. **MusicGen Style App**: A web UI for style-conditioned music generation
3. **MusicGen Style Demo Notebook**: A Jupyter notebook with examples of using MusicGen-Style

## Architecture and Components

### Demo Applications Architecture

```mermaid
graph TD
    A["User"] --> B["Demo Applications"]
    B --> C1["MusicGen App<br>musicgen_app.py"]
    B --> C2["MusicGen Style App<br>musicgen_style_app.py"]
    B --> C3["MusicGen Style Notebook<br>musicgen_style_demo.ipynb"]
    
    C1 --> D["MusicGen.get_pretrained()"]
    C2 --> D
    C3 --> D
    
    C1 --> E["MultiBandDiffusion<br>(Optional)"]
    C2 --> E
    C3 --> E
    
    D --> F["Audio Generation"]
    E --> F
    
    F --> G["Generated Audio"]
    
    subgraph "Core Components"
        D
        E
        F
    end
```

Sources: [demos/musicgen_app.py](demos/musicgen_app.py), [demos/musicgen_style_app.py](demos/musicgen_style_app.py), [demos/musicgen_style_demo.ipynb](demos/musicgen_style_demo.ipynb)

### Generation Pipeline Flow

```mermaid
flowchart TD
    A["User Input"] --> B["Input Processing"]
    B --> B1["Text Descriptions"]
    B --> B2["Audio Inputs<br>(Melody/Style)"]
    
    B1 --> C["Model Configuration"]
    B2 --> C
    C --> C1["Generation Parameters<br>(duration, top-k, etc.)"]
    
    C1 --> D["Audio Generation"]
    D --> D1["MODEL.generate()"] 
    D --> D2["MODEL.generate_with_chroma()"]
    
    D1 --> E{"Use MultiBand<br>Diffusion?"}
    D2 --> E
    
    E -->|"Yes"| F["Apply MBD"] 
    E -->|"No"| G["Default Output"]
    
    F --> H["Process Output"]
    G --> H
    
    H --> I["Return Results to UI"]
```

Sources: [demos/musicgen_app.py:112-171](demos/musicgen_app.py:112-171), [demos/musicgen_style_app.py:107-161](demos/musicgen_style_app.py:107-161)

## MusicGen App Implementation

The MusicGen App (`demos/musicgen_app.py`) provides a web interface for generating music from text descriptions and optional melody inputs.

### Key Components

```mermaid
classDiagram
    class MusicGenApp {
        +MODEL: global variable
        +MBD: global MultiBandDiffusion
        +USE_DIFFUSION: global flag
        +FileCleaner: utility class
    }
    
    class ModelManagement {
        +load_model(version)
        +load_diffusion()
    }
    
    class GenerationLogic {
        +_do_predictions(texts, melodies, duration, ...)
        +predict_full(model, text, melody, ...)
        +predict_batched(texts, melodies)
    }
    
    class UserInterface {
        +ui_full(launch_kwargs)
        +ui_batched(launch_kwargs)
        +toggle_audio_src(choice)
        +toggle_diffusion(choice)
    }
    
    class Utilities {
        +FileCleaner
        +make_waveform()
        +interrupt()
    }
    
    MusicGenApp --> ModelManagement
    MusicGenApp --> GenerationLogic
    MusicGenApp --> UserInterface
    MusicGenApp --> Utilities
    GenerationLogic --> ModelManagement
```

Sources: [demos/musicgen_app.py](demos/musicgen_app.py)

### Implementation Details

The app provides two UI modes:
- **Full UI** (`ui_full`): Extensive configuration options for advanced users
- **Batched UI** (`ui_batched`): Simplified interface for batch processing

Key functions:
- `load_model(version)`: Loads the specified MusicGen model
- `_do_predictions(texts, melodies, duration, ...)`: Core function that handles the generation process
- `predict_full(...)`: Handles prediction for the full UI, with extensive parameters
- `predict_batched(...)`: Simplified prediction for the batched UI

The UI includes:
- Text input for descriptions
- Audio input for melody conditioning
- Model selection dropdown
- Decoder selection (Default or MultiBand Diffusion)
- Parameter controls (duration, top-k, top-p, temperature, CFG coefficient)
- Output display for audio and visualization

Sources: [demos/musicgen_app.py:94-227](demos/musicgen_app.py:94-227), [demos/musicgen_app:244-384](demos/musicgen_app.py:244-384)

## MusicGen Style App Implementation

The MusicGen Style App (`demos/musicgen_style_app.py`) extends the basic MusicGen App with style conditioning capabilities.

### Key Components

```mermaid
classDiagram
    class MusicGenStyleApp {
        +MODEL: global variable
        +MBD: global MultiBandDiffusion
        +USE_DIFFUSION: global flag
        +FileCleaner: utility class
    }
    
    class ModelManagement {
        +load_model(version)
        +load_diffusion()
    }
    
    class GenerationLogic {
        +_do_predictions(texts, melodies, duration, ...)
        +predict_full(model, text, melody, ...)
    }
    
    class StyleFeatures {
        +set_style_conditioner_params(eval_q, excerpt_length)
        +Double CFG: text+style balance
    }
    
    class UserInterface {
        +ui_full(launch_kwargs)
        +toggle_audio_src(choice)
        +toggle_diffusion(choice)
    }
    
    MusicGenStyleApp --> ModelManagement
    MusicGenStyleApp --> GenerationLogic
    MusicGenStyleApp --> StyleFeatures
    MusicGenStyleApp --> UserInterface
    GenerationLogic --> StyleFeatures
```

Sources: [demos/musicgen_style_app.py](demos/musicgen_style_app.py)

### Style-Specific Features

The MusicGen Style App adds several features beyond the basic MusicGen App:

1. **Style Conditioning**:
   - Uses audio examples for style conditioning
   - Supports three modes: text-to-music, style-to-music, and text-and-style-to-music

2. **Double Classifier-Free Guidance (CFG)**:
   - Enhanced control for text-and-style conditioning
   - Two parameters: `cfg_coef` (alpha) for general guidance and `cfg_coef_beta` for text adherence

3. **Style Conditioner Parameters**:
   - `eval_q`: Controls the number of RVQ quantizers (1-6) in the style conditioner
   - `excerpt_length`: Controls the length of audio used for style extraction (up to 4.5 seconds)

The UI includes additional controls for these style-specific features along with explanations of how to use them effectively.

Sources: [demos/musicgen_style_app.py:107-161](demos/musicgen_style_app.py:107-161), [demos/musicgen_style_app.py:164-214](demos/musicgen_style_app.py:164-214), [demos/musicgen_style_app.py:234-331](demos/musicgen_style_app.py:234-331)

## MusicGen Style Demo Notebook

The MusicGen Style Demo notebook (`demos/musicgen_style_demo.ipynb`) provides examples for using MusicGen-Style programmatically.

### Key Examples

The notebook demonstrates three primary generation modes:

1. **Text-to-Music**:
   - Using only text descriptions
   - Basic Classifier-Free Guidance

2. **Style-to-Music**:
   - Using only audio style example without text
   - Shows how to configure the style conditioner

3. **Text-and-Style-to-Music**:
   - Combining text and style conditioning
   - Demonstrates Double CFG for balancing text and style adherence

Each example includes code for:
- Loading the model
- Setting generation parameters
- Configuring style conditioner parameters (when applicable)
- Generating and displaying audio

The notebook also provides explanations of key parameters and their effects on generation.

Sources: [demos/musicgen_style_demo.ipynb](demos/musicgen_style_demo.ipynb)

## Technical Implementation Details

### Model Loading and Management

The demo applications dynamically load models and manage resources:

```python
def load_model(version='facebook/musicgen-melody'):
    global MODEL
    if MODEL is None or MODEL.name != version:
        # Clear PyTorch CUDA cache and delete model
        del MODEL
        torch.cuda.empty_cache()
        MODEL = None  # in case loading would crash
        MODEL = MusicGen.get_pretrained(version)
```

This approach:
- Efficiently manages GPU memory
- Allows switching between different models
- Guards against memory leaks with proper cleanup

Sources: [demos/musicgen_app.py:94-103](demos/musicgen_app.py:94-103), [demos/musicgen_style_app.py:89-98](demos/musicgen_style_app.py:89-98)

### Generation Pipeline

The core generation pipeline is implemented in the `_do_predictions` function:

1. Set generation parameters (duration, top-k, etc.)
2. Process input text descriptions
3. Prepare melody/style audio inputs (if provided)
4. Generate audio tokens using the appropriate model method
5. Optionally apply MultiBand Diffusion for enhanced quality
6. Convert tokens to audio and create visualizations
7. Return processed outputs to the UI

The function handles both text-only generation and audio-conditioned generation (melody or style) through different model methods.

Sources: [demos/musicgen_app.py:112-171](demos/musicgen_app.py:112-171), [demos/musicgen_style_app.py:107-161](demos/musicgen_style_app.py:107-161)

### MultiBand Diffusion Integration

For enhanced audio quality, the demos support optional MultiBand Diffusion:

```python
if USE_DIFFUSION:
    tokens = outputs[1]
    outputs_diffusion = MBD.tokens_to_wav(tokens)
    outputs = torch.cat([outputs[0], outputs_diffusion], dim=0)
```

This integration:
- Returns both standard and diffusion-enhanced outputs
- Uses the MultiBandDiffusion model from AudioCraft
- Applies diffusion only when selected by the user

Sources: [demos/musicgen_app.py:143-154](demos/musicgen_app.py:143-154), [demos/musicgen_style_app.py:143-144](demos/musicgen_style_app.py:143-144)

### File Management

The demos include a `FileCleaner` class for managing temporary files:

```python
class FileCleaner:
    def __init__(self, file_lifetime: float = 3600):
        self.file_lifetime = file_lifetime
        self.files = []

    def add(self, path: tp.Union[str, Path]):
        self._cleanup()
        self.files.append((time.time(), Path(path)))

    def _cleanup(self):
        # Clean up expired files
```

This ensures temporary files (like generated audio and visualizations) are properly managed and cleaned up after their lifetime expires.

Sources: [demos/musicgen_app.py:62-80](demos/musicgen_app.py:62-80), [demos/musicgen_style_app.py:57-75](demos/musicgen_style_app.py:57-75)

## Configuration Options

### Common Parameters

| Parameter | Description | Default | Range |
|-----------|-------------|---------|-------|
| Model | MusicGen model variant | musicgen-melody | small, medium, large, melody, stereo variants |
| Duration | Length of generated audio | 10 seconds | 1-120 seconds |
| Top-k | Number of tokens to consider | 250 | ≥0 |
| Top-p | Probability threshold | 0.0 | 0.0-1.0 |
| Temperature | Sampling randomness | 1.0 | >0 |
| CFG coefficient | Classifier-free guidance | 3.0 | Typically 0-10 |

### MusicGen Style Parameters

| Parameter | Description | Default | Range |
|-----------|-------------|---------|-------|
| eval_q | RVQ quantizers in style conditioner | 3 | 1-6 |
| excerpt_length | Length of conditioning audio used | 3.0 | ≤4.5 seconds |
| cfg_coef_beta | Double CFG coefficient for text | 5.0 | Typically 1-9 |
| Double CFG | Use text+style double guidance | Yes | Yes/No |

Sources: [demos/musicgen_app.py:266-284](demos/musicgen_app.py:266-284), [demos/musicgen_style_app.py:264-275](demos/musicgen_style_app.py:264-275)

## Running the Demo Applications

### MusicGen App

```bash
python demos/musicgen_app.py [options]
```

### MusicGen Style App

```bash
python demos/musicgen_style_app.py [options]
```

Common command-line options:
- `--listen`: IP address to listen on
- `--username` and `--password`: For authentication
- `--server_port`: Server port
- `--inbrowser`: Automatically open in browser
- `--share`: Create a public link

Sources: [demos/musicgen_app.py:477-526](demos/musicgen_app.py:477-526), [demos/musicgen_style_app.py:337-379](demos/musicgen_style_app.py:337-379)

## Usage Scenarios

### Text-to-Music Generation

1. Enter a text description (e.g., "80s pop track with bassy drums and synth")
2. Select a model
3. Configure generation parameters
4. Click "Submit"
5. Listen to and download the generated music

### Melody-Conditioned Generation

1. Enter a text description
2. Upload a melody file (or record with microphone)
3. Select a melody-capable model (e.g., "musicgen-melody")
4. Configure generation parameters
5. Click "Submit"
6. The generated music will follow both the text and melody

### Style-Conditioned Generation

1. Upload a style reference audio (e.g., "electronic.mp3")
2. Configure style conditioner parameters (eval_q, excerpt_length)
3. Optionally enter a text description
4. Configure double CFG parameters (alpha and beta) if using both text and style
5. Click "Submit"
6. The generated music will reflect the style and/or text description

Sources: [demos/musicgen_app.py:296-338](demos/musicgen_app.py:296-338), [demos/musicgen_style_app.py:287-327](demos/musicgen_style_app.py:287-327), [demos/musicgen_style_demo.ipynb](demos/musicgen_style_demo.ipynb)

## Conclusion

The AudioCraft demo applications provide user-friendly interfaces to the powerful audio generation models in the repository. They showcase the capabilities of MusicGen and MusicGen-Style through web UIs and example notebooks, allowing users to generate music from text descriptions, melody inputs, and style examples without writing code.

The applications are highly configurable, with options for controlling generation parameters, model selection, and specialized features like style conditioning and MultiBand Diffusion enhancement. The implementation includes efficient resource management, a clean pipeline architecture, and robust file handling.

For more information about the underlying models, see [Core Models](#2) and for details on the conditioning mechanisms used, see [Conditioning Systems](#4).

---

# Page: MusicGen and Style Demos

# MusicGen and Style Demos

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [assets/epic.wav](assets/epic.wav)
- [audiocraft/grids/musicgen/musicgen_stereo_finetune_32khz.py](audiocraft/grids/musicgen/musicgen_stereo_finetune_32khz.py)
- [audiocraft/utils/export_legacy.py](audiocraft/utils/export_legacy.py)
- [demos/musicgen_app.py](demos/musicgen_app.py)
- [demos/musicgen_style_app.py](demos/musicgen_style_app.py)
- [demos/musicgen_style_demo.ipynb](demos/musicgen_style_demo.ipynb)

</details>



This document provides technical documentation for the demo applications available in the AudioCraft repository for MusicGen and MusicGen-Style models. These applications serve as user interfaces to demonstrate the audio generation capabilities of these models. For information about the underlying MusicGen model architecture, see [MusicGen](#2.1). For information about the MusicGen-Style model specifically, see [MusicGen-Style](#2.2).

## 1. Overview of Demo Applications

AudioCraft provides two primary demo applications for experiencing MusicGen's capabilities:

1. **MusicGen Demo**: A Gradio-based web interface for generating music from text descriptions, with optional melody conditioning.

2. **MusicGen-Style Demo**: A specialized interface for the style-conditioned version of MusicGen, which enables music generation based on both textual descriptions and audio style references.

Both demos are available as interactive web interfaces and as Jupyter notebook examples.

## 2. Demo Application Architecture

The demo applications are built using Gradio, a Python library for creating web interfaces for machine learning models. Below is a high-level architecture diagram of how the demo applications are structured:

```mermaid
flowchart TD
    User(("User")) --> |"Interacts with"| GradioUI["Gradio UI Interface"]
    GradioUI --> |"Submits text/audio"| ModelHandler["Model Handler"]
    
    subgraph "Demo Applications"
        GradioUI
        ModelHandler
        ProcessPool["Process Pool"]
        AudioProcessing["Audio Processing"]
    end
    
    ModelHandler --> |"Loads model"| MusicGenModels["MusicGen/MusicGen-Style Models"]
    ModelHandler --> |"Sets parameters"| ModelConfig["Generation Parameters"]
    ModelHandler --> |"Generates audio"| AudioGeneration["Audio Generation"]
    
    AudioGeneration --> |"Returns tensor"| AudioProcessing
    AudioProcessing --> |"Creates waveform"| ProcessPool
    ProcessPool --> |"Returns files"| GradioUI
    
    subgraph "Optional Components"
        MBD["MultiBand Diffusion"]
    end
    
    AudioGeneration -.-> |"Enhances audio"| MBD
    MBD -.-> |"Returns enhanced audio"| AudioProcessing
```

Sources: [demos/musicgen_app.py:30-171]()(demos/musicgen_app.py:30-171), [demos/musicgen_style_app.py:30-171]()(demos/musicgen_style_app.py:30-171)

## 3. MusicGen Demo Application

The standard MusicGen demo allows users to generate music based on text descriptions, with optional melody conditioning.

### 3.1 Interface and Controls

The MusicGen demo offers two interface modes:

1. **Full Interface**: Provides comprehensive control over generation parameters
2. **Batched Interface**: Simplified interface for quicker experimentation

```mermaid
flowchart TD
    subgraph "Input Controls"
        TextInput["Text Description"]
        MelodyInput["Optional Melody Input"]
        ModelSelect["Model Selection"]
        DecoderSelect["Decoder Selection"]
        DurationSlider["Duration"]
        GenerationParams["Generation Parameters"]
    end
    
    subgraph "Output Display"
        OutputVideo["Waveform Visualization"]
        OutputAudio["Generated Audio"]
        DiffusionOutput["MultiBand Diffusion Output"]
    end
    
    TextInput --> GenerationProcess["Generation Process"]
    MelodyInput --> GenerationProcess
    ModelSelect --> |"Selects model"| PretrainedModel["MusicGen.get_pretrained()"]
    DecoderSelect --> |"Optional"| MBD["MultiBandDiffusion.get_mbd_musicgen()"]
    DurationSlider --> GenerationParams
    GenerationParams --> MusicGenParams["model.set_generation_params()"]
    
    PretrainedModel --> GenerationProcess
    MusicGenParams --> GenerationProcess
    GenerationProcess --> OutputProcess["Output Processing"]
    OutputProcess --> OutputVideo
    OutputProcess --> OutputAudio
    
    MBD -.-> |"If selected"| OutputProcess
    OutputProcess -.-> DiffusionOutput
```

Sources: [demos/musicgen_app.py:244-297]()(demos/musicgen_app.py:244-297), [demos/musicgen_app.py:387-421]()(demos/musicgen_app.py:387-421)

### 3.2 Key Parameters

The following table outlines the key parameters available in the MusicGen demo:

| Parameter | Description | Default | Range |
|-----------|-------------|---------|-------|
| Model | MusicGen model variant | musicgen-stereo-melody | Various sizes from small to large |
| Duration | Length of generated audio | 10 seconds | 1-120 seconds |
| Top-k | Sampling: number of highest probability tokens to keep | 250 | ≥ 0 |
| Top-p | Nucleus sampling threshold | 0 | 0-1 |
| Temperature | Controls randomness in sampling | 1.0 | ≥ 0 |
| CFG Coefficient | Classifier-Free Guidance strength | 3.0 | Typically 1-15 |
| Decoder | Audio decoding method | Default | Default or MultiBand_Diffusion |

Sources: [demos/musicgen_app.py:268-284]()(demos/musicgen_app.py:268-284)

### 3.3 Model Variants

The MusicGen demo supports several pretrained model variants:

```mermaid
graph TD
    MusicGen["MusicGen Models"]
    MusicGen --> Mono["Mono Audio Models"]
    MusicGen --> Stereo["Stereo Audio Models"]
    
    Mono --> MonoSmall["musicgen-small"]
    Mono --> MonoMedium["musicgen-medium"]
    Mono --> MonoLarge["musicgen-large"]
    Mono --> MonoMelody["musicgen-melody"]
    Mono --> MonoMelodyLarge["musicgen-melody-large"]
    
    Stereo --> StereoSmall["musicgen-stereo-small"]
    Stereo --> StereoMedium["musicgen-stereo-medium"]
    Stereo --> StereoLarge["musicgen-stereo-large"]
    Stereo --> StereoMelody["musicgen-stereo-melody"]
    Stereo --> StereoMelodyLarge["musicgen-stereo-melody-large"]
    
    MonoMelody --> |"Supports"| MelodyCondition["Melody Conditioning"]
    MonoMelodyLarge --> |"Supports"| MelodyCondition
    StereoMelody --> |"Supports"| MelodyCondition
    StereoMelodyLarge --> |"Supports"| MelodyCondition
```

Sources: [demos/musicgen_app.py:268-274]()(demos/musicgen_app.py:268-274), [demos/musicgen_app.py:346-371]()(demos/musicgen_app.py:346-371)

## 4. MusicGen-Style Demo Application

The MusicGen-Style demo extends the standard MusicGen with style conditioning capabilities, allowing users to generate music based on both text descriptions and reference audio style.

### 4.1 Style Conditioning Concept

MusicGen-Style introduces a novel approach to music generation that combines text prompting with audio style references.

```mermaid
flowchart LR
    subgraph "Conditioning Inputs"
        TextInput["Text Description Input"]
        StyleInput["Audio Style Reference"]
    end
    
    subgraph "Conditioning Methods"
        TextOnly["Text-to-Music"]
        StyleOnly["Style-to-Music"]
        TextAndStyle["Text-and-Style-to-Music"]
    end
    
    TextInput --> TextOnly
    StyleInput --> StyleOnly
    TextInput --> TextAndStyle
    StyleInput --> TextAndStyle
    
    subgraph "Generation Parameters"
        SimpleCFG["Simple CFG (α)"]
        DoubleCFG["Double CFG (α, β)"]
        StyleParams["Style Conditioner\neval_q, excerpt_length"]
    end
    
    TextOnly --> SimpleCFG
    StyleOnly --> SimpleCFG
    TextAndStyle --> DoubleCFG
    StyleInput --> StyleParams
    
    DoubleCFG --> |"Formula: l_double = l_∅ + α[l_style + β(l_text,style - l_style) - l_∅]"| Generator["Music Generation"]
    SimpleCFG --> Generator
    StyleParams --> Generator
```

Sources: [demos/musicgen_style_app.py:301-314]()(demos/musicgen_style_app.py:301-314), [demos/musicgen_style_demo.ipynb:167-172]()(demos/musicgen_style_demo.ipynb:167-172)

### 4.2 Additional Style Parameters

MusicGen-Style introduces additional parameters specific to style conditioning:

| Parameter | Description | Range | Purpose |
|-----------|-------------|-------|---------|
| eval_q | Number of RVQ in style conditioner | 1-6 | Controls style information detail |
| excerpt_length | Length of audio used for style conditioning | ≤ 4.5 seconds | Determines style sample duration |
| CFG alpha (α) | Primary classifier-free guidance coefficient | Typically 3.0 | Controls overall conditioning strength |
| CFG beta (β) | Secondary coefficient for double CFG | Typically 1-9 | Balances text vs. style adherence |
| Double CFG | Whether to use double CFG formula | Yes/No | Required for text+style conditioning |

Sources: [demos/musicgen_style_app.py:266-271]()(demos/musicgen_style_app.py:266-271), [demos/musicgen_style_demo.ipynb:33-51]()(demos/musicgen_style_demo.ipynb:33-51)

### 4.3 Double Classifier-Free Guidance

A key innovation in MusicGen-Style is the Double Classifier-Free Guidance technique, which allows balancing between text and style adherence:

```mermaid
graph TB
    subgraph "Double CFG Components"
        EmptyToken["Empty Token Logits (l_∅)"]
        StyleLogits["Style Logits (l_style)"]
        TextStyleLogits["Text+Style Logits (l_text,style)"]
    end
    
    subgraph "Parameter Impact"
        Alpha["α parameter\nOverall guidance strength"]
        Beta["β parameter\nText influence strength"]
    end
    
    EmptyToken --> Formula["Double CFG Formula"]
    StyleLogits --> Formula
    TextStyleLogits --> Formula
    Alpha --> Formula
    Beta --> Formula
    
    Formula --> |"When β=1: Standard CFG"| StandardCase["Standard CFG behavior"]
    Formula --> |"When β>1: Boost text"| TextBoost["Stronger text adherence"]
    Formula --> |"When β<1: Reduce text"| StyleBoost["Stronger style adherence"]
    
    Formula --> |"l_double = l_∅ + α[l_style + β(l_text,style - l_style) - l_∅]"| FinalLogits["Final sampling logits"]
```

Sources: [demos/musicgen_style_demo.ipynb:167-172]()(demos/musicgen_style_demo.ipynb:167-172), [demos/musicgen_style_app.py:301-314]()(demos/musicgen_style_app.py:301-314)

## 5. Technical Implementation

### 5.1 Generation Process Flow

The following diagram illustrates the full generation process in the demo applications:

```mermaid
sequenceDiagram
    participant User
    participant UI as Gradio UI
    participant Handler as Model Handler
    participant Model as MusicGen/MusicGen-Style
    participant Processor as Audio Processor
    
    User->>UI: Enter text description
    User->>UI: (Optional) Upload melody/style audio
    User->>UI: Set generation parameters
    User->>UI: Click Submit
    
    UI->>Handler: Request generation
    Handler->>Model: Load appropriate model
    
    alt MusicGen-Style with audio
        Handler->>Model: set_style_conditioner_params(eval_q, excerpt_length)
    end
    
    Handler->>Model: set_generation_params(duration, top_k, etc.)
    
    alt With melody/style audio
        Model->>Model: generate_with_chroma()
    else Text only
        Model->>Model: generate()
    end
    
    alt MultiBand Diffusion selected
        Model->>Model: Get RVQ tokens
        Model->>Model: tokens_to_wav()
    end
    
    Model->>Handler: Return audio tensors
    Handler->>Processor: Process audio outputs
    Processor->>UI: Create waveform visualization
    Processor->>UI: Save audio files
    
    UI->>User: Display waveform and audio player
```

Sources: [demos/musicgen_app.py:112-171]()(demos/musicgen_app.py:112-171), [demos/musicgen_style_app.py:107-161]()(demos/musicgen_style_app.py:107-161)

### 5.2 Core Implementation Components

The demo applications consist of several key components:

1. **Model Loading**: `load_model()` function to initialize the appropriate MusicGen model variant
2. **Parameter Configuration**: `set_generation_params()` and `set_style_conditioner_params()` methods
3. **Generation Functions**: `_do_predictions()` wrapper around model generation methods
4. **Audio Processing**: `audio_write()` and `make_waveform()` for creating output files
5. **UI Components**: Gradio interface definitions with appropriate widgets

Sources: [demos/musicgen_app.py:94-109]()(demos/musicgen_app.py:94-109), [demos/musicgen_style_app.py:89-104]()(demos/musicgen_style_app.py:89-104)

### 5.3 Audio Preprocessing for Style/Melody

For melody and style conditioning, audio inputs undergo preprocessing:

```mermaid
flowchart LR
    AudioInput["Audio Input\n(File/Mic)"] --> SampleRate["Convert Sample Rate\nto 32kHz"]
    SampleRate --> Channels["Convert to Mono\nfor melody conditioning"]
    Channels --> Duration["Trim to specified duration"]
    Duration --> Tensor["Convert to PyTorch Tensor"]
    Tensor --> Model["Pass to model.generate_with_chroma()"]
```

Sources: [demos/musicgen_app.py:116-128]()(demos/musicgen_app.py:116-128), [demos/musicgen_style_app.py:111-124]()(demos/musicgen_style_app.py:111-124)

## 6. Usage Examples and Best Practices

### 6.1 Example Text Prompts

The demo applications include various example prompts to demonstrate different generation styles:

| Text Prompt | Purpose |
|-------------|---------|
| "An 80s driving pop song with heavy drums and synth pads in the background" | Demonstrates genre + instrumentation |
| "A cheerful country song with acoustic guitars" | Shows genre + mood specification |
| "90s rock song with electric guitar and heavy drums" | Illustrates decade + genre + instruments |
| "lofi slow bpm electro chill with organic samples" | Shows detailed style description |
| "Punk rock with loud drum and power guitar" | Demonstrates energy level specification |

Sources: [demos/musicgen_app.py:296-338]()(demos/musicgen_app.py:296-338), [demos/musicgen_style_app.py:287-299]()(demos/musicgen_style_app.py:287-299)

### 6.2 Recommended Parameter Settings

The following table provides recommended parameter settings for different usage scenarios:

| Scenario | CFG α | CFG β | eval_q | excerpt_length | Notes |
|----------|-------|-------|--------|----------------|-------|
| Text-only | 3.0 | N/A | N/A | N/A | Use simple CFG |
| Style-only | 3.0 | N/A | 1-3 | 1.5-4.5 sec | Use simple CFG |
| Text + Style | 3.0 | 4-5 | 1-3 | 1.5-4.5 sec | Use double CFG |
| Text-heavy + Style | 3.0 | 5-9 | 1-2 | 1.5-3.0 sec | Higher β for more text influence |
| Style-heavy + Text | 3.0 | 1-3 | 3-6 | 3.0-4.5 sec | Lower β for more style influence |

Sources: [demos/musicgen_style_app.py:301-314]()(demos/musicgen_style_app.py:301-314), [demos/musicgen_style_demo.ipynb:33-51]()(demos/musicgen_style_demo.ipynb:33-51)

### 6.3 Programmatic Usage

The MusicGen models can also be used directly through Python code, as demonstrated in the notebook examples:

```python
from audiocraft.models import MusicGen

# Initialize model
model = MusicGen.get_pretrained('facebook/musicgen-style')

# Set generation parameters
model.set_generation_params(
    duration=8,
    use_sampling=True,
    top_k=250,
    cfg_coef=3.0,
    cfg_coef_beta=5.0  # Only for text+style generation
)

# For style conditioning
model.set_style_conditioner_params(
    eval_q=1,  # Controls style information detail
    excerpt_length=3.0  # Length in seconds from reference
)

# Text-only generation
outputs = model.generate(["80s pop track with bassy drums and synth"])

# Text+Style generation (requires melody_wavs in correct format)
outputs = model.generate_with_chroma(
    descriptions=["8-bit old video game music"],
    melody_wavs=melody_waveform,
    melody_sample_rate=sr
)
```

Sources: [demos/musicgen_style_demo.ipynb:18-27]()(demos/musicgen_style_demo.ipynb:18-27), [demos/musicgen_style_demo.ipynb:98-161]()(demos/musicgen_style_demo.ipynb:98-161)

## 7. Limitations and Considerations

When using the MusicGen and MusicGen-Style demos, be aware of the following limitations:

1. **Generation Time**: Longer durations (>30s) can take significant time to generate
2. **Resource Requirements**: The demos require a GPU for reasonable performance
3. **Audio Quality**: The default decoder may produce artifacts, especially for drums and cymbals
4. **Style Conditioning**: Works best with clear, consistent reference audio under 4.5 seconds
5. **Text Descriptions**: Best results come from detailed descriptions including instruments, genre, and intended use

Sources: [demos/musicgen_app.py:345-377]()(demos/musicgen_app.py:345-377), [demos/musicgen_style_app.py:301-328]()(demos/musicgen_style_app.py:301-328)

## 8. Running the Demos

The demo applications can be run locally with the following commands:

```bash
# For standard MusicGen demo
python demos/musicgen_app.py [options]

# For MusicGen-Style demo
python demos/musicgen_style_app.py [options]
```

Common command-line options include:
- `--listen`: IP address to listen on (default: 127.0.0.1)
- `--server_port`: Port to run the server on
- `--share`: Whether to create a public link (using Gradio's sharing feature)
- `--inbrowser`: Automatically open in a browser window

Sources: [demos/musicgen_app.py:478-526]()(demos/musicgen_app.py:478-526), [demos/musicgen_style_app.py:337-380]()(demos/musicgen_style_app.py:337-380)

The notebook demo can be run in any Jupyter environment with:

```bash
jupyter notebook demos/musicgen_style_demo.ipynb
```

Sources: [demos/musicgen_style_demo.ipynb:1-7]()(demos/musicgen_style_demo.ipynb:1-7)

---

# Page: MAGNeT and JASCO Demos

# MAGNeT and JASCO Demos

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [audiocraft/grids/magnet/magnet_32khz.py](audiocraft/grids/magnet/magnet_32khz.py)
- [demos/jasco_demo.ipynb](demos/jasco_demo.ipynb)
- [demos/magnet_demo.ipynb](demos/magnet_demo.ipynb)
- [docs/JASCO.md](docs/JASCO.md)
- [docs/MAGNET.md](docs/MAGNET.md)
- [jasco_demo.ipynb](jasco_demo.ipynb)

</details>



## Purpose and Scope

This document provides a comprehensive guide to using the demonstration interfaces for MAGNeT (Masked Audio Generation using a Single Non-Autoregressive Transformer) and JASCO (Joint Audio and Symbolic Conditioning) models within the AudioCraft framework. These demos allow users to generate audio using pretrained models through simple interfaces. For detailed information about the model architectures and training methodologies, see the respective model documentation pages: [MAGNeT Model](#2.3) and [JASCO Model](#2.4).

## MAGNeT Demo Overview

MAGNeT is a non-autoregressive text-to-audio generation model capable of producing high-quality music and sound effects from text descriptions.

### Available Models

The MAGNeT demo supports six pretrained models:

| Model Name | Parameters | Type | Duration | Description |
|------------|------------|------|----------|-------------|
| facebook/magnet-small-10secs | 300M | Text-to-music | 10s | Small model for music generation |
| facebook/magnet-medium-10secs | 1.5B | Text-to-music | 10s | Medium model for music generation |
| facebook/magnet-small-30secs | 300M | Text-to-music | 30s | Small model for longer music generation |
| facebook/magnet-medium-30secs | 1.5B | Text-to-music | 30s | Medium model for longer music generation |
| facebook/audio-magnet-small | 300M | Text-to-sound | 10s | Small model for sound effects |
| facebook/audio-magnet-medium | 1.5B | Text-to-sound | 10s | Medium model for sound effects |

Sources: [demos/magnet_demo.ipynb:10-16](). [docs/MAGNET.md:36-41]()

### Demo Usage

The MAGNeT demo is available as:
1. A Jupyter notebook: `demos/magnet_demo.ipynb`
2. A Gradio web interface: `python -m demos.magnet_app --share`

#### Basic Workflow

```mermaid
flowchart TD
    A["Load Pretrained Model"] --> B["Set Generation Parameters"]
    B --> C["Provide Text Prompt"]
    C --> D["Generate Audio"]
    D --> E["Play/Save Results"]
    
    style A fill:#f9f9f9,stroke:#333,stroke-width:1px
    style B fill:#f9f9f9,stroke:#333,stroke-width:1px
    style C fill:#f9f9f9,stroke:#333,stroke-width:1px
    style D fill:#f9f9f9,stroke:#333,stroke-width:1px
    style E fill:#f9f9f9,stroke:#333,stroke-width:1px
```

Sources: [demos/magnet_demo.ipynb:21-28](), [demos/magnet_demo.ipynb:50-64]()

#### Loading a Model

```python
from audiocraft.models import MAGNeT

# For music generation
model = MAGNeT.get_pretrained('facebook/magnet-small-10secs')

# For sound effects generation
model = MAGNeT.get_pretrained('facebook/audio-magnet-small')
```

Sources: [demos/magnet_demo.ipynb:26-28](), [demos/magnet_demo.ipynb:130-132]()

#### Setting Generation Parameters

MAGNeT's generation can be customized with several parameters:

```python
model.set_generation_params(
    use_sampling=True,      # Use sampling if True, else argmax decoding
    top_k=0,                # Top-k used for sampling (0 to disable)
    top_p=0.9,              # Top-p used for sampling
    temperature=3.0,        # Initial softmax temperature
    max_cfg_coef=10.0,      # Initial classifier-free guidance coefficient
    min_cfg_coef=1.0,       # Final classifier-free guidance coefficient
    decoding_steps=[20, 10, 10, 10],  # Number of iterative decoding steps
    span_arrangement='stride1'  # Masking scheme (stride1 or nonoverlap)
)
```

For sound effects generation, the recommended parameters are slightly different, with higher temperature and classifier-free guidance values.

Sources: [demos/magnet_demo.ipynb:35-46](), [demos/magnet_demo.ipynb:54-64](), [demos/magnet_demo.ipynb:148-157]()

#### Generating Music

```python
from audiocraft.utils.notebook import display_audio

text = "80s electronic track with melodic synthesizers, catchy beat and groovy bass"

# Generate multiple variations of the same prompt
N_VARIATIONS = 3
descriptions = [text for _ in range(N_VARIATIONS)]

output = model.generate(descriptions=descriptions, progress=True, return_tokens=True)
display_audio(output[0], sample_rate=model.compression_model.sample_rate)
```

Sources: [demos/magnet_demo.ipynb:86-102]()

#### Generating Sound Effects

```python
text = "Seagulls squawking as ocean waves crash while wind blows heavily into a microphone."
N_VARIATIONS = 3
descriptions = [text for _ in range(N_VARIATIONS)]

output = model.generate(descriptions=descriptions, progress=True, return_tokens=True)
display_audio(output[0], sample_rate=model.compression_model.sample_rate)
```

Sources: [demos/magnet_demo.ipynb:175-184]()

## JASCO Demo Overview

JASCO is a temporally controlled text-to-music generation model that enables fine-grained control of the generated music through symbolic elements (chords, drums, melody) alongside text descriptions.

### Available Models

The JASCO demo supports four pretrained models:

| Model Name | Parameters | Controls | Description |
|------------|------------|----------|-------------|
| facebook/jasco-chords-drums-400M | 400M | Text, chords, drums | 10s music generation with chord and drum control |
| facebook/jasco-chords-drums-1B | 1B | Text, chords, drums | 10s music generation with chord and drum control |
| facebook/jasco-chords-drums-melody-400M | 400M | Text, chords, drums, melody | 10s music with chord, drum, and melody control |
| facebook/jasco-chords-drums-melody-1B | 1B | Text, chords, drums, melody | 10s music with chord, drum, and melody control |

Sources: [demos/jasco_demo.ipynb:12-15](), [docs/JASCO.md:36-39]()

### Demo Usage

The JASCO demo is available as:
1. A Jupyter notebook: `demos/jasco_demo.ipynb`
2. A Gradio web interface: `python -m demos.jasco_app`

#### Basic Workflow

```mermaid
flowchart TD
    A["Load Pretrained Model"] --> B["Set Generation Parameters"]
    B --> C["Define Conditioning Inputs"]
    C --> D["Generate Audio"]
    D --> E["Play/Save Results"]
    
    subgraph "Conditioning Inputs"
        F["Text Description"]
        G["Chord Progression"]
        H["Drum Pattern"]
        I["Melody"]
    end
    
    C --- F
    C --- G
    C --- H
    C --- I
    
    style A fill:#f9f9f9,stroke:#333,stroke-width:1px
    style B fill:#f9f9f9,stroke:#333,stroke-width:1px
    style C fill:#f9f9f9,stroke:#333,stroke-width:1px
    style D fill:#f9f9f9,stroke:#333,stroke-width:1px
    style E fill:#f9f9f9,stroke:#333,stroke-width:1px
```

Sources: [demos/jasco_demo.ipynb:26-29](), [demos/jasco_demo.ipynb:51-54](), [demos/jasco_demo.ipynb:77-88](), [demos/jasco_demo.ipynb:124-139](), [demos/jasco_demo.ipynb:166-185](), [demos/jasco_demo.ipynb:211-236]()

#### Loading a Model

```python
from audiocraft.models import JASCO

model = JASCO.get_pretrained('facebook/jasco-chords-drums-melody-400M', 
                             chords_mapping_path='../assets/chord_to_index_mapping.pkl')
```

Sources: [demos/jasco_demo.ipynb:26-29]()

#### Setting Generation Parameters

JASCO's generation can be customized with two main parameters:

```python
model.set_generation_params(
    cfg_coef_all=5.0,  # Classifier free guidance - fully conditional term
    cfg_coef_txt=0.0   # Classifier free guidance - text conditional term
)
```

Sources: [demos/jasco_demo.ipynb:36-42](), [demos/jasco_demo.ipynb:51-54]()

#### Text-Only Conditioning

```python
from audiocraft.utils.notebook import display_audio

# Set textual prompt
text = "Funky groove with electric piano playing blue chords rhythmically"

# Generate music with text conditioning only
output = model.generate(descriptions=[text], progress=True)

# Display the result
display_audio(output, sample_rate=model.compression_model.sample_rate)
```

Sources: [demos/jasco_demo.ipynb:77-88]()

#### Chord Conditioning

```python
# Set textual prompt
text = "Strings, woodwind, orchestral, symphony."

# Define chord progression as (chord, time_in_seconds) pairs
chords = [('C', 0.0), ('D', 2.0), ('F', 4.0), ('Ab', 6.0), ('Bb', 7.0), ('C', 8.0)]

# Generate music with text and chord conditioning
output = model.generate_music(descriptions=[text], chords=chords, progress=True)
```

Sources: [demos/jasco_demo.ipynb:124-139]()

#### Drum Conditioning

```python
import torchaudio

# Load drum prompt
drums_waveform, sr = torchaudio.load("../assets/sep_drums_1.mp3")

# Set textual prompt
text = "distortion guitars, heavy rock, catchy beat"

# Generate music with text and drum conditioning
output = model.generate_music(
    descriptions=[text],
    drums_wav=drums_waveform,
    drums_sample_rate=sr,
    progress=True
)
```

Sources: [demos/jasco_demo.ipynb:166-185]()

#### Combined Conditioning (Chords + Drums)

```python
# Load drum prompt
drums_waveform, sr = torchaudio.load("../assets/sep_drums_1.mp3")

# Set textual prompt
text = "string quartet, orchestral, dramatic"

# Define chord progression
chords = [('C', 0.0), ('D', 2.0), ('F', 4.0), ('Ab', 6.0), ('Bb', 7.0), ('C', 8.0)]

# Generate music with text, drums, and chord conditioning
output = model.generate_music(
    descriptions=[text],
    drums_wav=drums_waveform,
    drums_sample_rate=sr,
    chords=chords,
    progress=True
)
```

Sources: [demos/jasco_demo.ipynb:211-236]()

#### Advanced Conditioning (Melody + Drums + Chords)

The demo also includes an example of using melody conditioning with drums and chords, which requires extracting melody information from an audio file using a separate tool (DeepSalience).

Sources: [demos/jasco_demo.ipynb:242-327]()

## Demo Architecture and Integration

The demo interfaces are integrated into the broader AudioCraft framework, connecting to the core model implementations and utilities for seamless audio generation.

### MAGNeT and JASCO in the AudioCraft Architecture

```mermaid
graph TD
    subgraph "Demo Interfaces"
        A["magnet_demo.ipynb"]
        B["magnet_app.py"]
        C["jasco_demo.ipynb"]
        D["jasco_app.py"]
    end
    
    subgraph "Model API Layer"
        E["audiocraft.models.MAGNeT"]
        F["audiocraft.models.JASCO"]
    end
    
    subgraph "Core Components"
        G["BaseGenModel"]
        H["EnCodec Compression Model"]
        I["MAGNeT Language Model"]
        J["JASCO Language Model"]
        K["Conditioning System"]
    end
    
    A --> E
    B --> E
    C --> F
    D --> F
    
    E --> G
    F --> G
    
    G --> H
    G --> K
    
    E --> I
    F --> J
    
    style A fill:#f9f9f9,stroke:#333,stroke-width:1px
    style B fill:#f9f9f9,stroke:#333,stroke-width:1px
    style C fill:#f9f9f9,stroke:#333,stroke-width:1px
    style D fill:#f9f9f9,stroke:#333,stroke-width:1px
    style E fill:#f9f9f9,stroke:#333,stroke-width:1px
    style F fill:#f9f9f9,stroke:#333,stroke-width:1px
    style G fill:#f9f9f9,stroke:#333,stroke-width:1px
    style H fill:#f9f9f9,stroke:#333,stroke-width:1px
    style I fill:#f9f9f9,stroke:#333,stroke-width:1px
    style J fill:#f9f9f9,stroke:#333,stroke-width:1px
    style K fill:#f9f9f9,stroke:#333,stroke-width:1px
```

Sources: [demos/magnet_demo.ipynb:26](), [demos/jasco_demo.ipynb:29]()

### Audio Generation Process

```mermaid
sequenceDiagram
    participant User
    participant Demo as Demo Interface
    participant Model as MAGNeT/JASCO Model
    participant EnCodec as EnCodec Tokenizer
    participant LM as Language Model
    participant Generator as Audio Generator
    
    User->>Demo: Provide text prompt
    User->>Demo: Set conditioning (JASCO only)
    User->>Demo: Configure generation parameters
    Demo->>Model: Call generate() method
    
    Model->>LM: Initialize language model
    
    alt JASCO with conditioning
        Model->>Model: Process conditioning inputs
    end
    
    Model->>LM: Generate tokens
    LM->>LM: Apply classifier-free guidance
    
    alt MAGNeT (non-autoregressive)
        LM->>LM: Iterative masked prediction
    end
    
    Model->>EnCodec: Decode tokens to audio
    EnCodec->>Generator: Generate waveform
    Generator->>Demo: Return audio output
    Demo->>User: Display/play generated audio
    
    style User fill:#f9f9f9,stroke:#333,stroke-width:1px
    style Demo fill:#f9f9f9,stroke:#333,stroke-width:1px
    style Model fill:#f9f9f9,stroke:#333,stroke-width:1px
    style EnCodec fill:#f9f9f9,stroke:#333,stroke-width:1px
    style LM fill:#f9f9f9,stroke:#333,stroke-width:1px
    style Generator fill:#f9f9f9,stroke:#333,stroke-width:1px
```

Sources: [demos/magnet_demo.ipynb:86-102](), [demos/jasco_demo.ipynb:77-88]()

### JASCO Conditioning System

```mermaid
flowchart TD
    A["JASCO Model"] --> B["ConditioningProvider"]
    
    B --> C["Text Conditioner"]
    B --> D["Chords Conditioner"]
    B --> E["Drums Conditioner"]
    B --> F["Melody Conditioner"]
    
    C --> G["T5 Encoder"]
    D --> H["ChordEmbConditioner"]
    E --> I["DrumsConditioner"]
    F --> J["MelodyConditioner"]
    
    G --> K["Fused Conditioning"]
    H --> K
    I --> K
    J --> K
    
    K --> L["JASCO Language Model"]
    
    style A fill:#f9f9f9,stroke:#333,stroke-width:1px
    style B fill:#f9f9f9,stroke:#333,stroke-width:1px
    style C fill:#f9f9f9,stroke:#333,stroke-width:1px
    style D fill:#f9f9f9,stroke:#333,stroke-width:1px
    style E fill:#f9f9f9,stroke:#333,stroke-width:1px
    style F fill:#f9f9f9,stroke:#333,stroke-width:1px
    style G fill:#f9f9f9,stroke:#333,stroke-width:1px
    style H fill:#f9f9f9,stroke:#333,stroke-width:1px
    style I fill:#f9f9f9,stroke:#333,stroke-width:1px
    style J fill:#f9f9f9,stroke:#333,stroke-width:1px
    style K fill:#f9f9f9,stroke:#333,stroke-width:1px
    style L fill:#f9f9f9,stroke:#333,stroke-width:1px
```

Sources: [docs/JASCO.md:43-120](), [demos/jasco_demo.ipynb:124-139](), [demos/jasco_demo.ipynb:166-185](), [demos/jasco_demo.ipynb:211-236](), [demos/jasco_demo.ipynb:242-327]()

## Key Parameters and Advanced Usage

### Generation Parameters Comparison

| Parameter | MAGNeT | JASCO | Description |
|-----------|--------|-------|-------------|
| use_sampling | ✓ | - | Use sampling instead of argmax decoding |
| top_k | ✓ | - | Limit sampling to top k tokens |
| top_p | ✓ | - | Nucleus sampling probability threshold |
| temperature | ✓ | - | Controls randomness in token selection |
| max_cfg_coef | ✓ | - | Initial classifier-free guidance coefficient |
| min_cfg_coef | ✓ | - | Final classifier-free guidance coefficient |
| decoding_steps | ✓ | - | Number of iterative decoding steps |
| span_arrangement | ✓ | - | Masking scheme for non-autoregressive generation |
| cfg_coef_all | - | ✓ | Classifier-free guidance for full conditioning |
| cfg_coef_txt | - | ✓ | Classifier-free guidance for text conditioning |

Sources: [demos/magnet_demo.ipynb:35-46](), [demos/jasco_demo.ipynb:36-42]()

### Hardware Requirements

Both MAGNeT and JASCO demos require a GPU for practical use:
- MAGNeT: Recommended 16GB+ GPU memory, especially for medium-sized models
- JASCO: Similar GPU requirements, with additional memory needs for complex conditioning

Sources: [docs/MAGNET.md:25-26](), [docs/MAGNET.md:43-44]()

### Working with Different Model Sizes

When working with different model sizes, consider:
- Small models (300M/400M): Faster generation, lower resource requirements
- Medium/Large models (1B/1.5B): Higher quality output but require more GPU memory
- For limited GPU memory, prefer small models or reduce batch size/variations

Sources: [docs/MAGNET.md:36-41](), [docs/JASCO.md:36-39]()

### Common Troubleshooting

1. Out of memory errors:
   - Use smaller model variants
   - Reduce batch size or number of variations
   - Close other GPU-intensive applications

2. Slow generation:
   - MAGNeT's non-autoregressive approach is generally faster than autoregressive models
   - For JASCO, complex conditioning (especially melody) can slow down generation

3. Conditioning issues in JASCO:
   - Ensure chord format follows the expected pattern: `(chord_name, time_in_seconds)`
   - Drum samples should be properly formatted audio files
   - For melody conditioning, follow the preprocessing steps in the notebook

Sources: [demos/magnet_demo.ipynb:86-102](), [demos/jasco_demo.ipynb:166-185](), [demos/jasco_demo.ipynb:242-327]()

---

# Page: Utilities and Tools

# Utilities and Tools

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/audiocraft_linter.yml](.github/workflows/audiocraft_linter.yml)
- [.github/workflows/audiocraft_tests.yml](.github/workflows/audiocraft_tests.yml)
- [Makefile](Makefile)
- [audiocraft/data/__init__.py](audiocraft/data/__init__.py)
- [audiocraft/data/audio.py](audiocraft/data/audio.py)
- [audiocraft/data/audio_utils.py](audiocraft/data/audio_utils.py)
- [audiocraft/models/builders.py](audiocraft/models/builders.py)
- [audiocraft/utils/utils.py](audiocraft/utils/utils.py)
- [mypy.ini](mypy.ini)

</details>



This page documents the various utilities and tools provided by the AudioCraft framework to support audio processing, model building, and general operations. These utilities form the backbone of the framework, providing essential functionality for both model development and inference.

## Overview of Utilities

The AudioCraft utilities ecosystem consists of several specialized modules that handle different aspects of audio generation and processing tasks:

```mermaid
flowchart TD
    A["Utilities and Tools"] --> B["Audio Processing Utilities"]
    A --> C["Model Building Utilities"]
    A --> D["General Utilities"]
    A --> E["Development Tools"]
    
    B --> B1["Audio I/O Operations"]
    B --> B2["Format Conversion"]
    B --> B3["Normalization"]
    B --> B4["Visualization"]
    
    C --> C1["Model Builders"]
    C --> C2["Component Builders"]
    C --> C3["Debug Models"]
    
    D --> D1["Configuration Utilities"]
    D --> D2["Tensor Operations"]
    D --> D3["Sampling Methods"]
    D --> D4["Distributed Computation"]
    
    E --> E1["Testing Infrastructure"]
    E --> E2["Linting Tools"]
    E --> E3["Integration Tests"]
```

Sources: [audiocraft/data/audio.py](), [audiocraft/data/audio_utils.py](), [audiocraft/models/builders.py](), [audiocraft/utils/utils.py](), [Makefile]()

## Audio Processing Utilities

The audio processing utilities provide essential functions for loading, manipulating, and saving audio files, as well as normalizing and visualizing audio data.

### Audio I/O Operations

AudioCraft provides robust audio I/O utilities that abstract away the complexity of handling different audio formats:

```mermaid
flowchart LR
    A["Audio Files"] --> B["audio_info()"]
    A --> C["audio_read()"]
    
    B --> D["AudioFileInfo"]
    C --> E["WAV Tensor"]
    
    E --> F["audio_write()"]
    F --> G["Saved Audio File"]
    
    C --> H[_av_read]
    C --> I[soundfile.read]
    
    F --> J[_piping_to_ffmpeg]
    
    subgraph "Format Support"
        K["WAV, MP3, FLAC, OGG"]
    end
```

The core audio I/O functions:

- `audio_info()`: Returns metadata about an audio file (sample rate, duration, channels)
- `audio_read()`: Reads audio files of various formats into a PyTorch tensor
- `audio_write()`: Writes audio tensors to disk with format conversion and normalization
- `_av_read()`: Low-level function that uses PyAV for efficient audio decoding
- `_piping_to_ffmpeg()`: Sends audio data to ffmpeg for encoding

Sources: [audiocraft/data/audio.py:11-145]()

### Audio Normalization and Processing

AudioCraft provides several utilities for audio normalization and processing:

```mermaid
flowchart TD
    A["Raw Audio Tensor"] --> B["normalize_audio()"]
    
    B --> C{"Strategy?"}
    
    C -->|"peak"| D["Peak Normalization"]
    C -->|"rms"| E["RMS Normalization"]
    C -->|"loudness"| F["Loudness Normalization"]
    C -->|"clip"| G["Clipping"]
    
    D --> H["Normalized Audio"]
    E --> H
    F --> H
    G --> H
    
    I["PCM Conversion"] --> J["f32_pcm()"]
    I --> K["i16_pcm()"]
    
    L["Channel Processing"] --> M["convert_audio_channels()"]
    L --> N["convert_audio()"]
```

Key normalization and processing functions:

- `normalize_audio()`: Normalizes audio using different strategies (peak, RMS, loudness)
- `normalize_loudness()`: Normalizes audio to a target loudness in dB LUFS
- `f32_pcm()` and `i16_pcm()`: Convert audio to different PCM formats
- `convert_audio_channels()`: Converts audio to a specific number of channels
- `convert_audio()`: Converts audio sample rate and channels
- `compress()`, `get_mp3()`, `get_aac()`: Format conversion utilities

Sources: [audiocraft/data/audio_utils.py:21-374](), [audiocraft/data/audio.py:146-231]()

### Audio Visualization

AudioCraft includes utilities for visualizing audio as spectrograms:

- `get_spec()`: Generates mel-spectrograms from raw audio
- `save_spectrograms()`: Creates and saves spectrogram visualizations

These functions are particularly useful for visual inspection of generated audio and comparing different audio processing techniques.

Sources: [audiocraft/data/audio.py:234-351]()

## Model Building Utilities

The model building utilities provide functions to instantiate various models and components from configurations, making it easy to construct complex audio generation systems.

### Model Construction Flow

```mermaid
flowchart LR
    A["Configuration"] --> B["dict_from_config()"]
    B --> C["Builder Functions"]
    
    C --> D["get_compression_model()"]
    C --> E["get_lm_model()"]
    C --> F["get_jasco_model()"]
    C --> G["get_diffusion_model()"]
    C --> H["get_watermark_model()"]
    
    D --> I["EncodecModel"]
    E --> J["LMModel/MagnetLMModel"]
    F --> K["FlowMatchingModel"]
    G --> L["DiffusionUnet"]
    H --> M["WMModel"]
    
    subgraph "Component Builders"
        N["get_conditioner_provider()"]
        O["get_condition_fuser()"]
        P["get_codebooks_pattern_provider()"]
        Q["get_processor()"]
    end
    
    D --> N
    E --> N
    E --> O
    E --> P
    F --> N
    F --> O
```

Sources: [audiocraft/models/builders.py:11-145](), [audiocraft/models/builders.py:146-307](), [audiocraft/utils/utils.py:35-45]()

### Key Builder Functions

The builder module provides several functions for constructing different components of the audio generation system:

1. **Model Builders**:
   - `get_compression_model()`: Creates EncodecModel instances
   - `get_lm_model()`: Creates language model instances (LMModel/MagnetLMModel)
   - `get_jasco_model()`: Creates FlowMatchingModel instances for JASCO
   - `get_diffusion_model()`: Creates DiffusionUnet instances
   - `get_watermark_model()`: Creates watermarking model instances

2. **Component Builders**:
   - `get_encodec_autoencoder()`: Creates encoder/decoder pairs
   - `get_quantizer()`: Creates quantizer instances
   - `get_conditioner_provider()`: Creates conditioning providers
   - `get_condition_fuser()`: Creates condition fusers
   - `get_codebooks_pattern_provider()`: Creates pattern providers
   - `get_processor()`: Creates sample processors

3. **Debug Helpers**:
   - `get_debug_compression_model()`: Creates small compression models for testing
   - `get_debug_lm_model()`: Creates small language models for testing

Sources: [audiocraft/models/builders.py:44-397]()

## General Utilities

AudioCraft provides a set of general-purpose utilities for configuration handling, tensor manipulation, sampling, and distributed computation.

### Configuration Utilities

- `dict_from_config()`: Converts OmegaConf configuration objects to Python dictionaries

Sources: [audiocraft/utils/utils.py:35-45]()

### Data and Tensor Manipulation

```mermaid
flowchart TD
    A["Tensor Operations"] --> B["multinomial()"]
    A --> C["length_to_mask()"]
    A --> D["collate()"]
    A --> E["copy_state()"]
    
    F["Data Loading"] --> G["get_loader()"]
    F --> H["random_subset()"]
    F --> I["get_dataset_from_loader()"]
    
    J["Model Operations"] --> K["model_hash()"]
    J --> L["swap_state()"]
```

Key tensor and data utilities:

- `multinomial()`: Multi-dimensional version of torch.multinomial
- `length_to_mask()`: Converts sequence lengths to masks
- `collate()`: Special collation function for variable-length sequences
- `copy_state()`: Copies model state dictionaries with device/dtype conversion
- `get_loader()`: Creates dataloaders with optional subset sampling
- `random_subset()`: Creates random subsets of datasets
- `model_hash()`: Computes a hash of model parameters

Sources: [audiocraft/utils/utils.py:48-145](), [audiocraft/utils/utils.py:174-248](), [audiocraft/utils/utils.py:25-33]()

### Sampling Methods

AudioCraft provides specialized sampling methods for language models:

- `sample_top_k()`: Samples from the top-k distribution
- `sample_top_p()`: Implements nucleus sampling (top-p)

These functions are crucial for controlling the generation quality and diversity of the language models.

Sources: [audiocraft/utils/utils.py:88-141]()

### Distributed Computation Helpers

- `DummyPoolExecutor`: A lightweight alternative to ProcessPoolExecutor
- `get_pool_executor()`: Returns appropriate executor based on worker count
- `with_rank_rng()`: Decorator for rank-dependent random number generation

Sources: [audiocraft/utils/utils.py:144-223]()

## Development and Testing Tools

AudioCraft includes several tools and utilities for development, testing, and continuous integration.

### Testing Infrastructure

The repository provides comprehensive testing infrastructure:

```mermaid
flowchart TD
    A["Testing Tools"] --> B["Unit Tests"]
    A --> C["Integration Tests"]
    A --> D["Linting"]
    
    B --> E["pytest"]
    C --> F["INTEG_COMPRESSION"]
    C --> G["INTEG_MUSICGEN"]
    C --> H["INTEG_AUDIOGEN"]
    C --> I["INTEG_MBD"]
    C --> J["INTEG_WATERMARK"]
    
    D --> K["flake8"]
    D --> L["mypy"]
    
    M["CI/CD Pipeline"] --> N["GitHub Actions"]
    N --> O["audiocraft_tests.yml"]
    N --> P["audiocraft_linter.yml"]
    
    O --> B
    O --> C
    P --> D
```

The Makefile provides several targets for testing and development:

- `tests`: Runs unit tests with coverage reporting
- `tests_integ`: Runs integration tests for all models
- `linter`: Runs code linters (flake8 and mypy)
- `api_docs`: Generates API documentation
- `install`: Installs the package in development mode

GitHub Actions automate the execution of tests and linters on pull requests and pushes to the main branch.

Sources: [Makefile:16-44](), [.github/workflows/audiocraft_tests.yml:1-23](), [.github/workflows/audiocraft_linter.yml:1-18]()

## Integration with Core Systems

The utilities and tools described on this page serve as the foundation for the higher-level components in AudioCraft. They support the core models ([Core Models](#2)), architecture components ([Architecture Components](#3)), and conditioning systems ([Conditioning Systems](#4)).

```mermaid
flowchart LR
    A["Utilities and Tools"] --> B["Audio Processing Utilities"]
    A --> C["Model Building Utilities"]
    A --> D["General Utilities"]
    
    B --> E["Core Models"]
    B --> F["Demo Applications"]
    
    C --> E
    C --> G["Architecture Components"]
    C --> H["Conditioning Systems"]
    
    D --> E
    D --> G
    D --> H
    D --> F
    D --> I["Training Infrastructure"]
```

Sources: [audiocraft/models/builders.py](), [audiocraft/data/audio.py](), [audiocraft/utils/utils.py]()

This overview illustrates how the utilities and tools serve as building blocks for the entire AudioCraft framework, supporting everything from low-level audio processing to high-level model construction and training.

---

# Page: Audio Processing

# Audio Processing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Makefile](Makefile)
- [assets/bolero_ravel.mp3](assets/bolero_ravel.mp3)
- [audiocraft/data/audio.py](audiocraft/data/audio.py)
- [audiocraft/data/audio_utils.py](audiocraft/data/audio_utils.py)
- [mypy.ini](mypy.ini)

</details>



This document provides detailed information about the audio processing utilities in the AudioCraft library. These utilities handle audio file operations (reading and writing), format conversions, normalization, compression, and visualization. For information about the audio encoding models used for generation tasks, see [EnCodec and Compression Models](#3.1).

## Overview of Audio Processing in AudioCraft

The audio processing system provides fundamental capabilities to handle audio data throughout the library. These utilities serve as the foundation for both the model training pipeline and generation applications.

```mermaid
flowchart TD
    A["Audio Files"] --> B["Reading (audio_read)"]
    B --> C["Raw Audio Tensor"]
    C --> D["Format Conversion"]
    D --> E["Audio Normalization"]
    E --> F["Writing (audio_write)"]
    F --> G["Processed Audio Files"]
    
    D1["PCM Format"] -.-> D
    D2["Sample Rate"] -.-> D
    D3["Channels"] -.-> D
    
    E1["Peak"] -.-> E
    E2["RMS"] -.-> E
    E3["Loudness"] -.-> E
    E4["Clipping"] -.-> E
```

Sources: [audiocraft/data/audio.py:116-144](), [audiocraft/data/audio_utils.py:21-59](), [audiocraft/data/audio_utils.py:103-152]()

## Audio I/O Operations

AudioCraft provides robust functions for reading and writing audio files in different formats, leveraging specialized backends for optimal performance.

### Reading Audio Files

The `audio_read` function handles reading audio from files by selecting the most appropriate backend based on the file format:

- For FLAC and OGG files: Uses the SoundFile library
- For other formats (MP3, etc.): Uses the AV library for faster reading

```mermaid
flowchart TD
    A["audio_read()"] --> B{"File Format?"}
    B -->|"FLAC/OGG"| C["SoundFile Backend"]
    B -->|"MP3/Others"| D["AV Backend"]
    C --> E["_soundfile_info()"]
    D --> F["_av_read()"]
    E --> G["Audio Tensor"]
    F --> G
    
    H["Optional Parameters"] -.-> A
    H1["seek_time"] -.-> H
    H2["duration"] -.-> H
    H3["pad"] -.-> H
```

Key features of the audio reading functionality:
- Support for seeking to specific positions in audio files
- Reading only specified durations
- Optional padding to ensure fixed length outputs
- Automatic sample format conversion to 32-bit float

Sources: [audiocraft/data/audio.py:47-144]()

### Writing Audio Files

The `audio_write` function handles saving audio tensors to disk in various formats (WAV, MP3, OGG, FLAC) with configurable parameters:

```mermaid
flowchart TD
    A["audio_write()"] --> B{"Format Selection"}
    B -->|"WAV"| C["16-bit PCM"]
    B -->|"MP3"| D["libmp3lame Encoder"]
    B -->|"OGG"| E["libvorbis Encoder"]
    B -->|"FLAC"| F["FLAC Encoder"]
    
    A --> G["Normalization"]
    G --> H["_piping_to_ffmpeg()"]
    
    C --> H
    D --> H
    E --> H
    F --> H
    
    H --> I["Audio File on Disk"]
    
    J["Bitrate Options"] -.-> D
    K["Bitrate Options"] -.-> E
```

Key features of audio writing:
- Automatic normalization before saving
- Multiple format support
- Configurable bitrates for lossy formats
- Proper error handling to avoid partial writes

Sources: [audiocraft/data/audio.py:147-231]()

## Audio Format Conversion

AudioCraft includes utilities for converting audio between different formats, sample rates, and channel configurations.

### PCM Format Conversion

The library provides functions to convert between different PCM formats:

- `f32_pcm`: Converts audio to 32-bit float PCM (range: -1.0 to 1.0)
- `i16_pcm`: Converts audio to 16-bit integer PCM (range: -32768 to 32767)

Sources: [audiocraft/data/audio_utils.py:155-192]()

### Channel Conversion

The `convert_audio_channels` function handles different channel conversion scenarios:

```mermaid
flowchart TD
    A["convert_audio_channels()"] --> B{"Channel Scenario"}
    B -->|"Same Channels"| C["No Change"]
    B -->|"To Mono"| D["Average All Channels"]
    B -->|"From Mono to Multi"| E["Duplicate Mono Channel"]
    B -->|"Reduce Channels"| F["Select First N Channels"]
    B -->|"Unsupported"| G["ValueError"]
    
    C --> H["Output Audio Tensor"]
    D --> H
    E --> H
    F --> H
```

Sources: [audiocraft/data/audio_utils.py:21-51]()

### Sample Rate Conversion

The `convert_audio` function combines sample rate conversion with channel conversion:

```python
def convert_audio(wav: torch.Tensor, from_rate: float, to_rate: float, to_channels: int) -> torch.Tensor:
    wav = julius.resample_frac(wav, int(from_rate), int(to_rate))
    wav = convert_audio_channels(wav, to_channels)
    return wav
```

Sources: [audiocraft/data/audio_utils.py:54-59]()

## Audio Normalization

AudioCraft provides several strategies for normalizing audio through the `normalize_audio` function.

### Normalization Strategies

```mermaid
flowchart TD
    A["normalize_audio()"] --> B{"Strategy Selection"}
    
    B -->|"peak"| C["Scale by Maximum Value"]
    B -->|"clip"| D["Hard Clip to Threshold"]
    B -->|"rms"| E["Scale by RMS with Headroom"]
    B -->|"loudness"| F["ITU-R BS.1770-4 Standard"]
    
    C --> G["Normalized Audio"]
    D --> G
    E --> G
    F --> G
    
    E --> E1["_clip_wav()"]
    F --> F1["normalize_loudness()"]
    F1 --> F2["_clip_wav()"]
```

1. **Peak Normalization**: Scales the audio based on its maximum absolute value
   ```python
   rescaling = (scale_peak / wav.abs().max())
   if normalize or rescaling < 1:
       wav = wav * rescaling
   ```

2. **Clipping**: Simply clips the audio to the specified range
   ```python
   wav = wav.clamp(-scale_peak, scale_peak)
   ```

3. **RMS Normalization**: Scales based on root-mean-square value with headroom to avoid clipping
   ```python
   mono = wav.mean(dim=0)
   rescaling = scale_rms / mono.pow(2).mean().sqrt()
   if normalize or rescaling < 1:
       wav = wav * rescaling
   ```

4. **Loudness Normalization**: Uses the ITU-R BS.1770-4 loudness standard
   ```python
   wav = normalize_loudness(wav, sample_rate, loudness_headroom_db, loudness_compressor)
   ```

Sources: [audiocraft/data/audio_utils.py:62-152]()

## Audio Compression

AudioCraft includes utilities for compressing audio using various lossy formats.

### Compression Functions

```mermaid
flowchart TD
    A["Compression Utilities"] --> B["compress()"]
    A --> C["get_mp3()"]
    A --> D["get_aac()"]
    
    B --> E{"Format"}
    E -->|"mp3"| F["MP3 Compression"]
    E -->|"ogg"| G["OGG Compression"]
    E -->|"flac"| H["FLAC Compression"]
    
    F --> I["Compressed Audio"]
    G --> I
    H --> I
    
    C --> J["MP3 Specific Compression"]
    D --> K["AAC Specific Compression"]
    
    J --> L["Maintain Batch Shape"]
    K --> L
```

The primary compression functions include:

- `compress`: General compression utility supporting MP3, OGG, and FLAC formats
- `get_mp3`: Specialized function for MP3 compression that preserves batch shape
- `get_aac`: Advanced AAC compression with optional low-pass filtering

These functions are particularly useful for:
1. Data augmentation during training
2. Simulating real-world compression artifacts
3. Reducing file sizes for storage or transmission

Sources: [audiocraft/data/audio_utils.py:195-374]()

## Audio Visualization

AudioCraft provides tools for visualizing audio data through spectrograms.

### Spectrograms

The library includes two main functions for spectrogram creation:

1. `get_spec`: Generates mel-spectrograms from raw audio data
   ```python
   spectrogram = librosa.feature.melspectrogram(
       y=y, sr=sr, n_fft=n_fft, hop_length=hop_length
   )
   spectrogram_db = librosa.power_to_db(spectrogram, ref=np.max)
   ```

2. `save_spectrograms`: Creates and saves multiple spectrograms for comparison
   - Supports configurable FFT sizes and hop lengths
   - Adds color bars and labels
   - Handles multiple audio streams for side-by-side comparison

Spectrograms are particularly useful for visualizing:
- Audio features before and after processing
- Comparison between original and generated audio
- Quality assessment of audio models

Sources: [audiocraft/data/audio.py:234-351]()

## Audio Information

The `audio_info` function provides metadata about audio files:

```python
def audio_info(filepath: tp.Union[str, Path]) -> AudioFileInfo:
    filepath = Path(filepath)
    if filepath.suffix in ['.flac', '.ogg']:  # Handled by SoundFile
        return _soundfile_info(filepath)
    else:  # Handled by AV
        return _av_info(filepath)
```

The returned `AudioFileInfo` dataclass contains:
- `sample_rate`: The sample rate in Hz
- `duration`: The duration in seconds
- `channels`: The number of audio channels

Sources: [audiocraft/data/audio.py:40-69]()

## Integration with Model Training and Generation

The audio processing utilities form the foundation for audio handling throughout the AudioCraft library:

```mermaid
flowchart TD
    A["Audio Processing"] --> B["Data Loading"]
    A --> C["Model Training"]
    A --> D["Audio Generation"]
    A --> E["Evaluation"]
    
    B --> F["Datasets"]
    F --> C
    
    C --> G["Trained Models"]
    G --> D
    
    D --> H["Generated Audio"]
    H --> E
    
    A --> I["Preprocessing"]
    A --> J["Postprocessing"]
    
    I --> B
    D --> J
```

Key integration points:
- **Data Loading**: Reading and preprocessing audio files for training datasets
- **Training**: Audio normalization for consistent training signals
- **Generation**: Format conversion and normalization of generated audio
- **Evaluation**: Creating spectrograms to visually assess quality
- **Preprocessing**: Converting audio to model-compatible formats
- **Postprocessing**: Enhancing and normalizing model outputs

Sources: [audiocraft/data/audio.py](), [audiocraft/data/audio_utils.py]()

---

# Page: Model Building and Configuration

# Model Building and Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [audiocraft/models/builders.py](audiocraft/models/builders.py)
- [audiocraft/utils/utils.py](audiocraft/utils/utils.py)
- [config/solver/musicgen/musicgen_style_32khz.yaml](config/solver/musicgen/musicgen_style_32khz.yaml)
- [config/teams/labs.yaml](config/teams/labs.yaml)

</details>



This document describes the model building utilities and configuration system in AudioCraft. It explains how models are instantiated from configuration files, the builder functions that create model components, and how the configuration system manages model parameters.

For information about the training infrastructure that uses these models, see [Training Infrastructure](#5).

## Configuration System Overview

AudioCraft uses OmegaConf/Hydra for configuration management, allowing hierarchical specification of model parameters through YAML files. Configuration files define model architectures, hyperparameters, and training settings, which are then processed by builder functions to instantiate model components.

```mermaid
flowchart TB
    A["YAML Config Files"]
    B["OmegaConf Config Object"]
    C["Python Dictionary"]
    D["Model Instances"]
    
    A -->|"loaded by Hydra"| B
    B -->|"dict_from_config()"| C
    C -->|"builder functions"| D
    
    subgraph "Configuration Files"
        E["Base Configs"]
        F["Model Configs"]
        G["Solver Configs"]
        H["Team Configs"]
    end
    
    E --> A
    F --> A
    G --> A
    H --> A
```

Sources: [audiocraft/utils/utils.py:35-45](), [config/solver/musicgen/musicgen_style_32khz.yaml:1-59]()

## Model Building Architecture

The model building system uses specialized builder functions to instantiate different components of the AudioCraft models. These functions accept configuration objects and return initialized model instances with the appropriate parameters.

```mermaid
flowchart TB
    A["Configuration"]
    
    subgraph "Builder Functions"
        B["get_compression_model()"]
        C["get_lm_model()"]
        D["get_jasco_model()"]
        E["get_conditioner_provider()"]
        F["get_condition_fuser()"]
        G["get_codebooks_pattern_provider()"]
        H["get_diffusion_model()"]
        I["get_watermark_model()"]
    end
    
    subgraph "Model Components"
        J["CompressionModel (EnCodec)"]
        K["LMModel (Transformer)"]
        L["FlowMatchingModel (JASCO)"]
        M["ConditioningProvider"]
        N["ConditionFuser"]
        O["CodebooksPatternProvider"]
        P["DiffusionUnet"]
        Q["WMModel (AudioSeal)"]
    end
    
    A --> B
    A --> C
    A --> D
    A --> E
    A --> F
    A --> G
    A --> H
    A --> I
    
    B --> J
    C --> K
    D --> L
    E --> M
    F --> N
    G --> O
    H --> P
    I --> Q
```

Sources: [audiocraft/models/builders.py:11-67](), [audiocraft/models/builders.py:70-176]()

## Configuration to Model Flow

This diagram illustrates the process of turning a configuration into a functioning model, showing the key steps and transformations.

```mermaid
sequenceDiagram
    participant C as Config Files
    participant H as Hydra
    participant B as Builder Functions
    participant M as Model Components
    participant F as Final Model
    
    C->>H: Load and merge
    H->>B: Pass OmegaConf object
    B->>B: Convert to dict with dict_from_config()
    B->>M: Create components with parameters
    M->>F: Assemble into final model
    
    Note over B,M: Component creation includes:<br/>1. Encoder/Decoder<br/>2. Quantizer<br/>3. Conditioners<br/>4. Language Models
```

Sources: [audiocraft/models/builders.py:43-176](), [audiocraft/utils/utils.py:35-45]()

## Builder Functions

The following table lists the main builder functions and their purposes:

| Function | Purpose | Returns |
|----------|---------|---------|
| `get_compression_model()` | Creates audio compression models like EnCodec | `CompressionModel` |
| `get_lm_model()` | Creates language models for token generation | `LMModel` |
| `get_jasco_model()` | Creates JASCO models for music generation | `FlowMatchingModel` |
| `get_conditioner_provider()` | Creates conditioning systems | `ConditioningProvider` |
| `get_condition_fuser()` | Creates systems to fuse different conditions | `ConditionFuser` |
| `get_codebooks_pattern_provider()` | Creates patterns for codebook processing | `CodebooksPatternProvider` |
| `get_diffusion_model()` | Creates diffusion models | `DiffusionUnet` |
| `get_watermark_model()` | Creates audio watermarking models | `WMModel` |

Sources: [audiocraft/models/builders.py:43-397]()

## Detailed Builder Function Anatomy

Let's examine the structure of a typical builder function using `get_compression_model()` as an example:

```mermaid
flowchart TB
    A["get_compression_model(cfg)"]
    B["Extract model-specific config"]
    C["Extract parameters from config"]
    D["Create sub-components"]
    E["Instantiate and return model"]
    
    A --> B
    B --> C
    C --> D
    D --> E
    
    subgraph "Sub-component creation"
        F["get_encodec_autoencoder()"]
        G["get_quantizer()"]
    end
    
    D --> F
    D --> G
    
    F --> H["encoder, decoder"]
    G --> I["quantizer"]
    
    H --> E
    I --> E
```

Sources: [audiocraft/models/builders.py:70-91]()

## Configuration Conversion

A key utility in the model building process is the `dict_from_config()` function, which converts OmegaConf configuration objects to Python dictionaries that can be used for model instantiation.

```python
# Example of dict_from_config() usage
kwargs = dict_from_config(getattr(cfg, "transformer_lm"))
n_q = kwargs["n_q"]
# kwargs can now be used with ** operator for model instantiation
```

Sources: [audiocraft/utils/utils.py:35-45](), [audiocraft/models/builders.py:139-140]()

## Component Configuration Extraction

The builder functions systematically extract configuration parameters for specific components:

```mermaid
flowchart LR
    A["Configuration Object"] --> B["Extract encoder config"]
    A --> C["Extract quantizer config"]
    A --> D["Extract LM config"]
    A --> E["Extract conditioner config"]
    
    B --> F["Encoder constructor"]
    C --> G["Quantizer constructor"]
    D --> H["LM constructor"]
    E --> I["Conditioner constructor"]
    
    F --> J["Encoder instance"]
    G --> K["Quantizer instance"]
    H --> L["LM instance"]
    I --> M["Conditioner instance"]
```

Sources: [audiocraft/models/builders.py:43-176]()

## Conditioning System Configuration

Conditioning systems are particularly complex and have their own specialized building process:

```mermaid
flowchart TB
    A["get_conditioner_provider(output_dim, cfg)"]
    B["Extract conditioners config"]
    C["Create dictionary for conditioners"]
    
    A --> B
    B --> C
    
    C --> D["Create T5Conditioner"]
    C --> E["Create LUTConditioner"] 
    C --> F["Create ChromaStemConditioner"]
    C --> G["Create JASCO-specific conditioners"]
    C --> H["Create CLAPEmbeddingConditioner"]
    C --> I["Create StyleConditioner"]
    
    D & E & F & G & H & I --> J["Create ConditioningProvider"]
    J --> K["Return ConditioningProvider"]
```

Sources: [audiocraft/models/builders.py:178-227]()

## Example Configuration File Structure

Below is an example of a configuration file structure for a MusicGen-style model:

```yaml
# Hierarchical configuration with imports
defaults:
  - musicgen/default
  - /model: lm/musicgen_lm 
  - override /conditioner: style2music
  - override /dset: audio/default
  
# Model parameters
compression_model_checkpoint: //pretrained/facebook/encodec_32khz
channels: 1
sample_rate: 32000

# Generation parameters
generate:
  lm:
    use_sampling: true
    top_k: 250
    top_p: 0.0
    cfg_coef: 3.0
```

Sources: [config/solver/musicgen/musicgen_style_32khz.yaml:1-40]()

## Debug and Testing Utilities

AudioCraft includes functions for creating simplified model instances for debugging and unit testing:

| Function | Purpose | Usage |
|----------|---------|-------|
| `get_debug_compression_model()` | Creates a simplified EnCodec model | Unit testing |
| `get_debug_lm_model()` | Creates a simplified LM model | Unit testing |

Sources: [audiocraft/models/builders.py:257-335]()

## Integration with Training System

The model building system integrates with the training infrastructure through the solver configurations:

```mermaid
flowchart LR
    A["Config Files"] --> B["Hydra Config Processing"]
    B --> C["Model Building"]
    B --> D["Solver Configuration"]
    
    C --> E["Model Components"]
    D --> F["Training Parameters"]
    
    E & F --> G["Solver (e.g., MusicGenSolver)"]
    
    G --> H["Training Process"]
```

Sources: [config/solver/musicgen/musicgen_style_32khz.yaml:1-59]()

## Environment-Specific Configuration

AudioCraft supports environment-specific configurations through team configuration files:

```mermaid
flowchart TB
    A["Team Config (labs.yaml)"]
    B["Environment Selection"]
    
    A --> B
    
    B --> C["AWS Config"]
    B --> D["FAIR Config"]
    B --> E["Darwin Config"]
    B --> F["RSC Config"]
    
    C & D & E & F --> G["Environment-specific paths"]
    G --> H["Used by Hydra for resolving references"]
```

Sources: [config/teams/labs.yaml:1-28]()

## Conclusion

The model building and configuration system in AudioCraft provides a flexible framework for creating and customizing audio generation models. By using a hierarchical configuration system based on OmegaConf/Hydra, the codebase maintains separation between model specifications and implementation, allowing for easy experimentation with different model architectures and hyperparameters.