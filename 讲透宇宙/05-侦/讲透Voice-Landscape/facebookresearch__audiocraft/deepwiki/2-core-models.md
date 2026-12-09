<!-- source: DeepWiki mcp.deepwiki.com · repo facebookresearch/audiocraft · page 2 Core Models · fetched 2026-12-09 -->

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

