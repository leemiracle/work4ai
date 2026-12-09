<!-- source: DeepWiki mcp.deepwiki.com · repo facebookresearch/audiocraft · page 1 Overview · fetched 2026-12-09 -->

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

